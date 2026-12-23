# Learning reasoning procedures across 30 domains

> **Kept as history.** EIC no longer follows this document. [What the system is now](README.md). Links into the old `verification` folder open the last version that held it.

Open the [local workspace](http://127.0.0.1:8714/) and choose **Discover → Reason across 30 domains → Run skill**. Leave the teaching examples empty for the recorded study. [Startup instructions](CONNECTIONS.md) cover the local server and optional MCP access.

EIC constructs executable procedures for answering questions about collections and relationships. It starts with examples, chooses the order in which to tackle the questions, identifies mistakes on other development cases and retries with extra evidence. It can reuse a successful procedure inside a later one. A separate interpreter checks the programs. No model service or external actions are involved.

## Inspect a result

1. Expand **Inspect the learned procedures**. Each fold shows how many cases the learner received, how many it checked, its mistakes, and its final expressions.
2. Open a domain. EIC replays the archived measurements with the procedures learned while that domain's kernel was excluded. Check the individual endpoints, resource units and definition locations. Enter a meter name to focus the trace.
3. Choose **Study → Try a new case**. Replace the draft with a JSON object such as the following. Blank domain and meter fields select a new case.

~~~json
{
  "measures": [
    {"endpoint":"delay", "direction":"lower", "reference":18, "probe":11},
    {"endpoint":"energy", "direction":"lower", "reference":4, "probe":6}
  ]
}
~~~

Each procedure returns a set. A panel-wide flag returns the entire set when true and an empty set when false. All four folds must agree to report a new prediction. Agreement is fallible. Replaying a recorded domain or reopening the same study adds no new validation evidence.

## Review EIC's own learning

Run **Invent → Autonomous practice** or **Learn from observations** in the same project as an active 30-domain study. EIC [applies the learned procedures](bridge/continuum/reflection.py) to compare the new numeric trial with its prior on match count, mean error and worst error. Open a numeric trial in **Project memory** to inspect the review.

When two search orders compete, the review also compares training error and search work, measured as visits plus projections. A faster search can still lose accuracy. Any loss, disagreement or absence of a gain blocks priority in the next trial. The existing numeric checks still determine whether a method qualifies. A trial that actually uses a reviewed search preference records the study as a dependency. Withdrawing the study withdraws such dependent trials. A review displayed alongside independently obtained measurements remains a historical annotation.

## Teach an unrelated task

Use a new project. In **Reason across 30 domains**, attach [routes.json](examples/routes.json) under **Optional teaching examples**. Run the skill, choose **Try a new case**, and attach [junction.json](examples/junction.json). The second case has a fork and a cycle. The learned procedure predicted `park` and `gate` in the local test. Neither file is loaded by the recorded study.

The teaching file declares ordered arrays of `fields`, `relations` and `goals`. Supply 8–96 labeled examples from at least eight independent source groups. A case contains the following data.

| Key | Meaning |
| --- | --- |
| `nodes` | 1–128 distinct local names. Names identify entities within a case. |
| `facts` | One set of node names per field, up to twelve fields. |
| `links` | One list of ordered node pairs per relation, up to three relations and 512 links per relation. |
| `start` | The initial node set for this query. |
| `group` | A source identity shared by related cases. Omit for prediction. |
| `answers` | One set per goal, up to five goals. Omit for prediction. |

Use short names containing letters, numbers, spaces, dots, underscores or hyphens. State every declared field and relation, even for empty sets. Keep target labels and their proxies out of the facts. Group by the underlying source or process. A structural fingerprint rejects renamed copies and can also reject distinct graphs it cannot distinguish. It cannot detect all forms of leakage.

A new batch with the same ordered schema in the same project must use fresh cases and groups. EIC uses earlier valid cases as development evidence and tests on the new groups. It rechecks the incumbent on the whole new batch and retires contradicted predictions even if no replacement passes. Each project stores up to 384 cases per schema. **Withdraw study** removes its authority and follows the recorded dependencies. History and earlier exports can still contain the original data.

## What the learner receives

The [evidence adapter](bridge/continuum/reasoning/evidence.py) checks 63 repository files against the release inventory, including native pair and meter identities. The [checkpoint](../06_Competitive_Validation/phase_i/checkpoint.json) supplies 101 interpreted endpoints, the objective directions and the reference judgments. The [dependency index](../06_Competitive_Validation/phase_i/resource_dependencies/README.md) supplies typed links between source locations and recorded target sets. Static dependencies are possible paths. They do not establish which paths executed or caused a particular outcome.

The [search process](bridge/continuum/reasoning/induction.py) receives only integer positions, membership sets, directed links, starting sets, discovery answers, a budget and eligible prior graphs. The executable language includes set operations, existence, a conditional, one-link steps and repetition over newly reached members. It contains no domain switch, stored winning expressions, generated Python, endpoint constants or node identity tests. An isolated Python process separates inputs from grading code. This is a software boundary on one local machine.

Engineers supply the questions, the evidence representation, search operators and evaluation rules. In particular, the adapter uses rise, fall and stability with relative and absolute tolerance 1e−12, along with the preferred direction. It supplies an invariance assumption by reversing both order and preference on discovery examples. The vocabulary of source node kinds and link types is shared across the panel. The learner infers which classes, edge subsets, filters, direction and iteration to use. It checks up to 1,500 candidates per search and 63 nodes per program. Only unseen members advance into another repetition.

The [controller](bridge/continuum/reasoning/engine.py) assigns 28 kernels to four groups of seven by source digest. D02, D03 and D04 stay together. Each fold starts with two discovery groups plus any eligible history, adds cases with wrong predictions and can make a final attempt with all discovery cases. It orders goals using independent search results and compares proposals with and without reuse. It records every fold's programs before opening any evaluation set. The [set interpreter](bridge/continuum/reasoning/execution.py) independently rechecks the bit-mask learner. A trial requires exact predictions on all development and withheld cases, with positive and negative evidence per goal. No test error is used to repair the scored candidate.

## Recorded audit

The [machine-readable report](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/reasoning.json) records all 30 domains, fold assignments, procedures, attempts and controls. Each check requires exact membership of a whole set. There are four questions per comparison and three per meter, or 30 × 4 + 194 × 3 = 702 checks.

| Procedure or control | Exact withheld sets |
| --- | ---: |
| First attempt using two discovery groups per fold | 595 / 702 |
| Final teaching examples, disabling reuse | 694 / 702 |
| All development data in one pass without reuse, 1,500 attempts per goal | 698 / 702 |
| All development data in one pass without reuse, 3,000 attempts per goal | 696 / 702 |
| Selected procedures after development feedback | 702 / 702 |
| Same procedures with reversed node indices and link presentation | 702 / 702 |

Four selected procedures used the library to recognize opposing changes. Including preliminary attempts and alternative searches, the adaptive run evaluated 10,615 candidates. These comparisons have different total costs. A larger search can favor an expression that fits its development cases better and transfers worse.

All four folds matched the separate sign check on every one of 1,554 synthetic comparison panels of one to four endpoints. None of four shuffled outcome controls fit all discovery judgments. The synthetic check and all expected results live outside the learner.

These are correlated checks of selected questions on known research data. The software and tests were developed with access to this public panel. The folds isolate data within a run. Independent replication calls for fresh tasks, groups and observations. The [native cycle](NATIVE.md) uses the separately supplied source archive to run new pairs and combines these comparison procedures with [learned stream operators](STREAMS.md). The recorded study alone establishes neither general intelligence nor real-world effectiveness in the 30 domains.

## Reproduce and integrate

From `07_Workspace` with the [workspace environment](CONNECTIONS.md), run the following commands. The browser check also needs Playwright and Chromium.

~~~powershell
python -B verification/reasoning.py
python -B -m unittest discover -s tests -p "test_*.py"
python -B tests/reasoning_browser.py
~~~

The first command creates temporary memory, regenerates the audit and compares the bytes with the recorded file. The audit uses the same local controller as the workspace. Tests also cover noisy labels, graph direction, cycles, disagreement, duplicate evidence, cancellation, re-learning and transitive withdrawal.

~~~python
from bridge.registry import execute

project = "recorded-study"
study = execute("eic.reason", {"project": project})["result"]["data"]
replay = execute("eic.infer", {"project": project, "method": study["run"], "domain": "D17"})
print(replay["result"]["data"]["measures"])
~~~

The same calls are available over HTTP or through MCP with `--project-memory`. Project records, inputs and derived data remain in local SQLite storage. Use non-sensitive examples. See [numeric learning and storage](LEARNING.md) for the shared project controls.
