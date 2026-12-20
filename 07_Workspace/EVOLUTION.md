# Language expansion and prospective evaluation

This protocol fixes the comparison before gathering its first fresh results. The task is to predict the direction of a **new** reference–probe difference at each of 101 registered endpoints. Forecasts use earlier observations and the intended contrast. The [native adapters](NATIVE.md) determine which interventions exist. No new control is selected by looking at a replication outcome.

## Primary test

A run starts from a fresh project or the project's last qualified library. The first evaluation uses a new project. It takes 18 development pairs per profile, then **three consecutive blocks**. Each block supplies 12 additional observations per profile as anchors and 12 independent replications of those settings. That makes 2,700 pairs, 5,400 model executions and 3,636 scored predictions across 30 profiles in 28 kernel groups.

- The 18 adjustable profiles use balanced, shuffled strengths of 0.5, 1 and 1.5. The twelve fixed contrasts keep their registered intervention. Draw a different seed for each pair.
- Learn only from the development pairs and earlier blocks' anchors. Within a block, each prediction may additionally see its own anchor. No other anchor from that block enters that prediction. Record the learned operators, programs and every forecast before drawing any replication seeds for the block. Replication outcomes never become training rows, including in later blocks.
- Run the previous EIC [stream search](bridge/continuum/native/methods.py) on the last three development observations plus the anchor, with the preceding four as the previous episode. Keep shared kernels together in its four validation folds. Also predict the anchor's direction unchanged. These are the two primary controls.
- The learned method must strictly exceed **both** controls in **each** block on total correct predictions and mean per-profile accuracy. Abstentions count as misses. A missing result, partial block, tie on a primary measure or failed integrity check prevents qualification. Report all blocks in order. No best-window selection or retry of a finished test.
- Also report average accuracy across 28 kernel groups, pooled plurality, plurality at the requested setting, the same induction procedure starting from its base language and the initial learned program held fixed. Break plurality ties by the most recent matching observation. Report each profile separately, including losses and ties.

A pass establishes a repeated advantage under this particular protocol. It does not imply improvement on each individual domain, superiority to all controls, a rising score at every step or transfer to field conditions. Several profiles have deterministic endpoints. Endpoints and trials sharing inputs are correlated. The comparison with a fresh base language tests how much the retained vocabulary contributed beyond the additional history available to both methods.

## Decision and audit

Only a fully qualified run may publish a library in project memory. On later runs the saved program must also be beaten in aggregate before replacement. The saved library carries definitions and a program. It carries no measured response table. Withdrawal invalidates dependent uses. Project history retains the original records, measurements, controls, seed assignments and evidence of forecast order.

## Run the study

Use the [native installation](NATIVE.md) and select **Expand language** in the [workspace](http://127.0.0.1:8714/). On a narrow screen use search for `eic.evolve`. Choose a project name and click **Run skill**. This can take several minutes. Up to four worker processes execute batches in parallel. Stop is cooperative and outstanding processes may finish. A partial study cannot publish a method. Open **Project memory** to inspect comparisons, new definitions, the selected program, individual profiles and event order.

From `07_Workspace`, a Python client can use the same registry.

~~~python
from bridge.registry import execute

result = execute("eic.evolve", {"project": "operator-study"})
print(result["result"]["summary"])
study = result["result"]["data"]
print(study["run"], study["state"])
~~~

### What grows

The [search worker](bridge/continuum/language/discover.py) receives arrays of numeric observations and the existing vocabulary. At each step it sees the earlier response as a one-hot indicator for each possible next symbol, the earlier setting, the requested setting, the magnitude of the earlier change and a unit constant. It receives no profile name, endpoint key, original source code, seed or answer for a future test. Expressions can add, subtract, multiply, compare for equality, take the smaller or larger value or compute an absolute gap.

The learner constructs register updates and pointwise expressions. A scan starts at zero and iterates its inferred update over the available history. Register values are clipped to ±1,000,000. The interpreter turns a nonnegative final score for each class plus 0.25 into relative weights. Ties favor the most recent tied symbol. These weights do not establish calibrated probabilities.

The [controller](bridge/continuum/language/induction.py) reserves the last six development steps from expression generation. It compares a shortlist on those steps, using equal weight for the earlier and reserved periods. The loss in each period is the misclassification rate plus multiclass Brier loss. Simpler syntax breaks ties. A separate [scalar interpreter](bridge/continuum/language/runtime.py) checks the vector search's scores. Expressions that improve on the raw response indicator in the reserved period can enter a trial library. EIC turns repeated input names into shared parameters and checks that expanding the new call recreates the selected expression.

Each generation can add four definitions. Later searches can substitute new argument expressions and place a previous operation inside another register update. Definitions are immutable, content-addressed and restricted to earlier dependencies. The library holds at most 24 operations and the search considers the last six as new building blocks. These operations extend the available vocabulary within an arithmetic and register interpreter. The software does not modify its own Python runtime or invent unrestricted instructions.

### Use a qualified method

**Predict a symbol** accepts a query setting and events in the form `[symbol, setting, size]`. For example, `{"query":1,"events":[["a",1,0.3],["b",0.5,0.1],["a",1,0.2]]}`. Predictions use the observed alphabet. Open an individual definition and choose **Use operation** to apply it directly to numeric sequences. Supply one equal-length array per numbered argument. The `eic.operator` skill takes `project`, `method` (the study run ID) and `case` (a JSON string). A new use creates a dependent record. The full library is retained as a research artifact when its selected program qualifies. Other entries have development checks only.

### Tests

From `07_Workspace`, run `python -B -m unittest discover -s tests -p test_language.py`. With Playwright and Chromium installed, `python -B tests/language_browser.py` checks the interface against an isolated synthetic project. The live study uses the original ZIP and local project storage. The [verification tool](verification/language_study.py) can export the first completed study in a project with `--project NAME --export RUN --file PATH`, and replay it with `--file PATH` in temporary memory. Add `--native` to re-execute the original kernels.
