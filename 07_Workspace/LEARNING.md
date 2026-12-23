# EIC local learning runtime

> **Kept as history.** EIC no longer follows this document. [What the system is now](README.md). Links into the old `verification` folder open the last version that held it.

For [fresh native experiments](NATIVE.md), [stream discovery](STREAMS.md) or [reasoning over sets and relationships](REASONING.md), open **Discover**. All learning paths share project memory, withdrawal, local controls and the skill registry.

An active study in the same project [reviews numeric trials](REASONING.md#review-eics-own-learning). It can block priority for a search order that sacrifices accuracy to reduce work. Numeric promotion still requires the original validation checks.

Open the [workspace](http://127.0.0.1:8714/) and choose **Invent → Autonomous practice → Run skill**. See [startup and client configuration](CONNECTIONS.md) if the server is stopped. No model key or network access is needed for learning.

## Follow a method through the system

1. Choose a project name and run **Autonomous practice**. EIC first learns or reopens the procedures from all 30 recorded domains. A withdrawn study stays withdrawn. Fresh trials then use the D02 service simulator by default. The learner prioritizes all six available measurements and allows 16 simulator trials after a pilot. Expand **Simulator and objectives** to change the profile, ranges or measurement list. A second run resumes from eligible experience. A fresh check needs both accuracy and variation above tolerance. After all requested methods pass, the system stays idle.
2. Open a trial to inspect its equation, prior and candidate errors, observed ranges and event log. **Project memory** survives a browser refresh or server restart. A learning run ID identifies its method. The outer HTTP receipt has a separate ID.
3. Select a current trial and **Apply method**. The form starts at each input's midpoint. Edit the inputs and optionally supply named changes, their costs, harm limits, capacity, protected reserve and incumbent. An empty object requests a forecast alone. EIC maximizes the predicted response over all feasible subsets, including doing nothing. It excludes combinations outside observed input ranges. The planner accepts at most twelve *offered* changes and has no two-action limit. No external actions are issued.
4. **Record outcome** links a later measurement to the selected inputs and prediction. A miss outside tolerance retires the method and dependent results. A new program can be built in shadow from exploration data and the new reading. A fresh, disjoint batch must pass before it can be used. Duplicate readings preserve the first receipt. Conflicting readings create a dispute. For an incorrect training fact, use **Revise evidence**, select **correct** and supply the zero-based sample ID and value. **Withdraw** retires the evidence without fitting a correction.
5. **Stop learning** requests a stop at the next checkpoint. The current isolated search can finish before the stop takes effect. Previously committed trials remain in memory. The ordinary **Stop waiting** button on other skills only dismisses the client request.

[Desktop practice result](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/practice-1440.png) · [Phone result](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/practice-390.png) · [Skill catalog](http://127.0.0.1:8714/api/skills)

## Choosing experiments

With **Settings** blank, EIC runs a [local pilot](bridge/continuum/design.py) to find simulator inputs that produce observable variation. It varies every pair of the five controls at three levels over eleven intervals within 0–1, keeping the other three at each combination of 0, 0.5 and 1. Shared measurements reduce 2,970 grids to 11,308 distinct simulator calls per profile. The pilot is separate from the simulator trial limit.

Each objective gets its own grid. The ranking favors changes along both axes, a larger minimum change relative to the observed spread, more distinct outputs and wider intervals. The ledger records each winning grid, its measurements and a digest of all probes. The same project can reuse the design with the same instrument. Pilot observations do not enter the fit or its test. EIC draws new continuous inputs inside the selected ranges. These local checks do not establish accuracy outside those ranges.

To bypass the pilot, supply explicit settings such as `{"source":[0.1,1],"wear":[0,1]}`. An output that stays constant on a fresh recheck is listed separately. Change the input ranges to investigate it. The linked screenshots show an explicit two-objective run.

## Reproduce the integrated run

From `07_Workspace`, run `python -B verification/practice.py` in the workspace environment. The [replay](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/practice.py) supplies the [saved sampling seeds](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/practice.json) to the simulator in temporary project memory. It verifies the regenerated ranges, measurement digests, methods, reviews, variation and scores. A second call with unchanged inputs must perform no new trials.

| Simulator | Pilot probes | Construction trials | Fresh rechecks with varying outputs | Withheld predictions on rechecks |
| --- | ---: | ---: | ---: | ---: |
| D02 service | 11,308 | 6 | 6 | 84 / 84 |
| D03 grid | 11,308 | 6 | 6 | 84 / 84 |
| D04 water | 11,308 | 6 | 6 | 84 / 84 |

The 36 trials used one active reasoning study. The search fitted each measurement within its selected ranges. No paired search-order comparison occurred in these runs. The [review test](tests/test_reasoning.py) separately exercises priority, veto and withdrawal. The profiles share an implementation. They provide three simulator settings and no independent field replications.

## Supply a new problem

Use **Invent → Learn from observations** with a CSV of normalized, dimensionless numeric inputs and one final measured outcome. Choose simple, unique column names starting with a letter. Provide one to six inputs, finite values within ±1 billion and 24–256 distinct input vectors after lagging. Equal inputs are rejected to avoid leakage between partitions. For evenly spaced series, allow up to three preceding input rows. Only inputs are lagged. At most eight current and historical features can enter a method.

Keep data from different systems in different projects. The project, ordered columns, output, lags and instrument profile bind the method. Repeating an input in the same scope is rejected. To inspect a previous result use its recorded ID. New column names create a new binding. Fragments from other eligible methods of matching width can influence search inside that project.

The same registry supports Python and HTTP. In a Python session started from `07_Workspace`, the following runs the practice loop and retrieves recent records.

```python
from bridge.registry import execute

practice = execute("eic.develop", {"project": "service-study", "rounds": 4})
print(practice["result"]["summary"])
memory = execute("eic.memory", {"project": "service-study"})
for row in memory["result"]["data"]["rows"]:
    print(row["state"], row["outcome"], row["run"])
```

For a single simulator trial use `eic.experiment`. For a CSV use `eic.learn`. The direct follow-up skills are `eic.forecast`, `eic.outcome` and `eic.revise`. The stateless `eic.station` skill separately checks explicit W or kW hourly observations using the kit's versioned BCSO and UBSRL subset.

## What changes with experience

| Layer | Supplied by engineering | Determined at runtime |
| --- | --- | --- |
| Measurement | [Dispatch instruments](bridge/research.py) for D02, D03 and D04, CSV parser, user-selected inputs and objectives | [Practice](bridge/continuum/development.py) prioritizes uncovered or uncertain objectives using recent results and estimated work. A failed objective can receive more examples and a deeper search within the declared limits. |
| Construction | [Numeric language](bridge/continuum/synthesis.py) with positional inputs, addition, subtraction, multiplication, minimum, maximum, linear combinations and fitted intercepts | Graph structure, coefficients, offsets and useful lags. The worker checks simple features, removes empirical affine duplicates, fits sparse combinations and can fit main effects before searching the residual. |
| Evaluation | [Controller](bridge/continuum/learning.py) with fixed tolerance and withheld partition | New measurements selected by disagreement and coverage, submitted graphs, errors, promotion or abstention. The worker receives numeric training rows, limits and eligible unweighted fragments. No expected graph, objective name, held labels or winning plan enters its input. |
| Search policy | Equal final observation sets and equal per-search visit limits | Operator frequency and retained fragments propose a new order. A shadow comparison can earn priority on later tasks. Regression or a tie restores the default. A losing primary submission cannot use the shadow score to switch answers. |
| Continuity | [SQLite journal](bridge/continuum/journal.py) and [decision code](bridge/continuum/decisions.py) | Reuse, delayed errors, dependencies, dispute, withdrawal and replacement. A stale completion cannot overwrite a newer project commit. |

The solver uses bounded data expressions. It cannot write application code, modify the evaluator, grant itself authority or train foundation-model weights. Feature depth limits one feature, while the budget limits visits per search. Up to six features can be combined. A repeated minimum or maximum can suggest a limit on the output. EIC estimates that bound from discovery cases, fits the remaining observations and compares the resulting program against an ordinary fit on all development cases. Both searches share the visit budget. A failed objective receives a larger measurement pool on its next attempt.

The ledger meters repeated attempts, projections and search time separately. A practice session may run multiple searches per round and up to 24 simulator trials per request. There is no unattended daemon.

The learner gets an initial subset, then optional additional measurements from a separate pool. A quarter of inputs, rounded down, are withheld. Time series reserve the last quarter. Other tasks partition by a digest of inputs only. The controller seals the graph and forecasts before scoring. It checks all measured training and withheld errors against the tolerance, reinterprets the graph independently and checks consistent results under reversed column order. A trial is local evidence. A good fit does not establish causation, safe extrapolation or accuracy on another population.

## Evidence and reproduction

The [original kit replay](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/baseline.json) reproduced 14 JSON records for seed 125926194, including the original failures and boundary sweeps. Both the saved and fresh seed 202788446 produced 120 optimal simulator plans, held all 20 shuffled cases and preserved one simulated receipt through restart. The saved search order regressed on later problems and was withdrawn. All 60 operations ran in the original simulator. Each workspace run lists only the instrumented operations it used.

The [additional trial record](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/challenge.json) uses a separate problem generator and 32 post-submission inputs per task. The initial identity predictor passed only the eight unchanged-rule controls. The public development seed was 719815569922.

| Task | Passed all 32 with a qualified method | Held |
| --- | ---: | ---: |
| Nonzero offset | 20/20 | 0 |
| Interaction with a varying scale and offset | 8/8 | 0 |
| Delayed response | 8/8 | 0 |
| Bounded observation noise | 8/8 | 0 |
| Unchanged identity rule | 8/8 | 0 |
| Shuffled or unrelated labels | 0/8 | 8 |
| Sine outside the vocabulary | 0/8 | 8 |

The original vocabulary preserves zero at all-zero inputs. It passed zero of twenty offset cases at each search depth. The new worker fits an intercept and coefficients from data. This is an engineered increase in expressiveness. The new offset set has different examples and measurement budgets, so it is not a paired comparison with the original sweep.

In the [five-task strategy trace](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/strategy.json) the third task reached the same accuracy with 3 versus 11 feature visits in the final fit. The fourth used 15 versus 14, triggering rollback. Shadow comparisons cost extra work. This trace cannot establish an overall speedup. The [planning test](tests/test_continuum.py) learns a response from simulated continuous observations and tests the page 100 counterexample with capacities 0, 7, 6 and 10. The interaction remains in the model even when the maximizing plan omits it.

Run these commands from `07_Workspace` with the workspace dependencies. The browser test uses Playwright and Chromium, a temporary loopback server and temporary project memory. The challenge output must be a new path.

```powershell
python -B -m unittest discover -s tests -p "test_*.py"
python -B tests/practice_browser.py
python -B tests/visual.py --exact
python -B verification/challenge.py "$env:TEMP/eic-challenge-$([guid]::NewGuid()).json" --seed 719815569922
python -B verification/verify_package.py "$HOME/Downloads/EIC-Coding-Agent.zip"
```

The package audit also needs `pypdf` 6.9.2. It pins the outer archive, checks every inner digest, matches the PDF text of all 112 pages to the machine-readable design, checks the reference HTML and ten brand assets, and exercises the adapted imports against 60 contract tests plus the kit's 90 earlier tests. For full baseline comparison, run the original kit's two proofs and both boundary commands in its integrated README, using the seeds above and sibling `replay` and `fresh` directories. Pass their parent to the audit with `--runs`.

The [requirements register](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/traceability.csv), [operation contracts](bridge/kit/operations.csv) and [simulator test crosswalk](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/mechanisms.csv) preserve the supplied IDs. Reference line numbers and test paths refer to the extracted kit. The workspace copies the operating subset with relative imports. The RC-3.0 subset manifest matches the repository's release manifest at `c1c839ac25d794a57bae7f07efbfe88d828ba5a3`. The full ontology and private four-policy study are outside this build.

## Operating limits

This is a single-user research workspace. SQLite files under `~/.eic/continuum` or `EIC_STATE_DIR` contain local observations, programs, receipts and history in plaintext. Project names separate experiments but do not authenticate people. Use non-sensitive data. Withdrawal prevents reuse and preserves history. It does not erase old exports. In a trusted local environment the standard-library subprocess and the evaluator share the same computer. They do not provide adversarial isolation or independent scientific review.

The tested capability is bounded acquisition and reuse of numeric procedures. Independent improvement across open-ended domains, a production model, live account authorization, deployment, clinical validation and unrestricted recursive self-improvement remain unproven.
