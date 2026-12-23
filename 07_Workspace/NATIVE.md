# Fresh native experiments

> **Kept as history.** EIC no longer follows this document. [What the system is now](README.md). Links into the old `verification` folder open the last version that held it.

The [runner](bridge/continuum/native/panel.py) executes original software from the separately supplied 183,539,316-byte source ZIP. The ZIP and extracted packages remain off GitHub. The [Phase I registry](../06_Competitive_Validation/provenance/domain_smoke/execution_registry.csv) identifies 30 profiles in 28 packages. D02, D03 and D04 share an implementation.

## Run a fresh cycle

After [setup](CONNECTIONS.md), open [Autonomous research](http://127.0.0.1:8714/), choose a project and select **Run skill**. Default settings run three discovery rounds followed by a separate confirmation. Each round executes both arms in all 30 profiles, for 240 individual model executions by default. Select three to five discovery rounds and one to four simultaneous workers. Four or more discovery rounds allow a prediction error to trigger a repeat before confirmation even on a first run.

Set **Research cycles** to 2–5 to run a [series](bridge/continuum/series.py) from one request. Each cycle commits independently before the next starts. Its measurements become available for development, and any retained procedure can guide later tests. The summary links each cycle and compares its decisions. A failed or stopped cycle ends the series. The server does not schedule more work after the selected count.

The same skill is available from Python in `07_Workspace`.

~~~python
from bridge.registry import execute

result = execute("eic.native", {"project": "native-series", "rounds": 4, "cycles": 2})
print(result["result"]["summary"])
print(result["result"]["data"]["run"])
~~~

Open **Project memory** to inspect the observations, settings, forecast changes and event order. Reusing a project brings the most recent complete cycle's measurements into development and compares the new method with any active procedure from the same implementation. A withdrawn cycle and its dependents are excluded. Stop requests are cooperative. Workers already running may finish. A stopped or incomplete cycle cannot replace the active procedure.

## How the learner works

1. The [controller](bridge/continuum/native/cycle.py) verifies the archive and opens or learns the [comparison procedures](REASONING.md). It generates a fresh seed per profile and round. Project memory tracks used seeds, including those planned in a partially completed cycle.
2. EIC applies its learned comparison procedures to the new paired measurements. A separate direct calculation checks the direction of each change. The next test can vary contrast strength in 18 profiles, or repeat a disputed setting. Twelve profiles have fixed contrasts. The adapters determine the available tests.
3. The [search](bridge/continuum/native/methods.py) learns [state transitions](STREAMS.md) for predicting each endpoint's next direction. It tests 14 subsets of response, relative change size, objective direction and contrast strength with three memory options. These use the latest observation, the latest two or the full sequence. Four development folds keep profiles with a common kernel together. The algorithm ranks 42 combinations by correct predictions, abstentions, state count and input count. It refits the selected combination using all development measurements.
4. EIC records the learned graph and predictions **before** drawing confirmation seeds. It repeats the latest contrast on fresh inputs. A candidate with no abstentions can qualify for local trials if it matches or beats the initial method and repeating the last observation. Replacing a saved method additionally requires strictly more matches than that method. The first eligible procedure can equal the baseline. All decisions remain inspectable.

## Observed performance

An early prototype scored 29 of 101 directions with 25 abstentions against 96 for repeating the last observation. It was held. The procedure followed transitions inferred from short histories beyond their reliable range. The revised search also considers resetting its memory. We ran three consecutive cycles using that revision, four discovery rounds per cycle, with 450 distinct seeds and 900 original model executions in total.

| Cycle | New procedure | Initial procedure | Repeat last | Saved procedure | Decision |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 | 91 / 101 | 91 | 91 | — | Retain one state for trials |
| 2 | 92 / 101 | 90 | 90 | 90 | Replace with eight states |
| 3 | 91 / 101 | 91 | 91 | 91 | Keep the eight-state procedure |

In the second cycle, both changes from the baseline correctly predicted a tie, on the D08 response-time percentile and D09 measured operating cost. The advantage did not repeat in the third cycle. Many observations are deterministic or correlated. These are predictions for another replication of the chosen contrasts within these same profiles. They do not establish a sustained advantage or general intelligence.

The [verification file](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/native-learning.json) records the seed draws, learned transition graphs, forecast seals, measurement digests and scores. With the source ZIP installed, run `python -B verification/native_learning.py` to repeat the three cycles in temporary memory. Only the seed draws and run lengths enter the controller. The check requires identical measured values and settings, learned procedures, predictions, scores and retention decisions. The deployed skill never reads this file.

### Separate two-cycle browser test

A [second project](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/native-series.json) ran two cycles automatically in one request, using the default three discovery rounds. Across 480 executions, both candidates fell short of repeating the last observation. The first scored 85 of 101 with one abstention against 94, and the second scored 89 of 101 against 90. EIC used the earlier observations in the second cycle and held both procedures out of use. These five cycles across two projects include examples of improvement, ties and regressions. Replay this second project with `python -B verification/native_learning.py --series --file verification/continuum/native-series.json`.

## Run the source check

Use CPython 3.14 and a local virtual environment. From `07_Workspace`, install `python -m pip install -r requirements-native.txt`. By default the runner reads `Thirty_System_Source_Archives(2).zip` from the user's Downloads folder. To use a different location set `EIC_NATIVE_ARCHIVE` in the server or terminal environment. Only the exact [registered release](../06_Competitive_Validation/phase_i/source_inventory/README.md) is accepted.

~~~powershell
python -B verification/native_sources.py
python -B verification/native_sources.py --seed 160875024509404
~~~

The first command uses new random seeds. The second reproduces the [saved arm-order test](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/continuum/native-order.json). All 30 reference/probe pairs ran twice, with the order reversed in a new process. All 101 selected endpoints in each arm matched the repeat at relative and absolute tolerance 1e−9. This checks order dependence for these seeds only. Optional `--save` accepts a new output file.

The [worker](bridge/continuum/native/child.py) verifies the inner archive and kernel hashes, stages files in temporary directories and blocks network connections and child commands through Python audit events. These are trusted local Python programs. Process separation and audit events provide no OS sandbox. Each process handles one domain, with up to four processes at a time and a timeout of 480 seconds per worker.

## Experimental scope

The [adapters](bridge/continuum/native/instruments.py) specify permitted controls, selected normal scenarios and finite observation windows. Endpoint names and preferred directions come from the existing research checkpoint. No historical result is returned as a fresh measurement. The runner uses the original source functions, with new seeds or requests. Some deterministic inputs can still produce identical results. Synthetic administration, logistics, ordinary service loads and offline settlement fixtures have no authority over outside systems.

The D08 window is 48 hours because six hours can leave a county with an undefined mean. D14 tests wet bulb temperature. D23 runs 64 days so its demand change reaches the model after day 50. D26 uses a synthetic wind contrast. D29 permits the existing benign availability fixture only and rejects incident activity. D30 checks conservation, nonnegative balances and finality. D01 and D06 change the question or requirement itself.

Thirteen adapters additionally compare a recorded common input digest, sometimes covering only a subset of inputs. A shared seed by itself does not guarantee a matched workload. These are software experiments, with no claim of field validation or competitive superiority.
