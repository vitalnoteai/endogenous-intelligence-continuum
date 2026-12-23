# Learning from ordered observations

> **Kept as history.** EIC no longer follows this document. [What the system is now](README.md). Links into the old `verification` folder open the last version that held it.

A procedure can now remember earlier events, update its state and emit a symbol for every new event. EIC learns the number of states, the transitions, the responses and whether a previous procedure can simplify a new one. The [native experiment cycle](NATIVE.md) uses the same learner for sequences of measured changes.

## Try two tasks

1. Open the [workspace](http://127.0.0.1:8714/). Use search to select **Invent a stream procedure**. Choose a new project, attach [signals.json](examples/signals.json) and run it. Inspect the transition table and the checks on seven withheld sequences.
2. Use **Apply procedure** and enter `a b a b`. The first event and third event are identical. Their outputs differ because the procedure remembers the earlier input.
3. In the same project, teach [labels.json](examples/labels.json). The search compares learning directly with using the first procedure as an input transformation. The example reuses the two learned states and adds a one-state mapping. The second task matches all seven withheld sequences. Applying it to `a b a b` gives `Y Y X X`.
4. Open **Project memory** to follow the dependency back to the first result. Withdrawing the first procedure withdraws its dependent procedures and applications. Repeated submissions with the same task name require new inputs and group IDs.

A Python client in `07_Workspace` can run the same interface.

~~~python
from pathlib import Path
from bridge.registry import execute

project = "new-series"
for name in ("signals", "labels"):
    observations = Path(f"examples/{name}.json").read_text(encoding="utf-8")
    learned = execute("eic.induce", dict(project=project, examples=observations))
    method = learned["result"]["data"]
    print(method["run"], method["state"], method["score"])
if method["state"] == "trial":
    tested = execute("eic.transduce", dict(project=project, method=method["run"], events="a b a b"))
    print(tested["result"]["data"]["output"])
~~~

## Supply a different task

Each file contains a task name and 8–192 examples from at least eight source groups. An example supplies `group`, `input` and `output`. Each distinct input has 1–128 tokens and one output per token. Keep all related cases in one group. Symbols are short ASCII strings, with up to 96 distinct inputs and 96 distinct responses in a training packet. Earlier evidence from the same task joins the next development set. One in four new groups in hash order is held out. Group independence and label quality depend on the supplier.

The [controller](bridge/continuum/streams.py) replaces symbols with integer IDs. A [standalone worker](bridge/continuum/automata.py) builds a prefix tree of observed histories. It tries merging states in three orders, recursively checking their shared continuations. Successful folds can create loops. In conflicting traces, the most frequent label gets the vote and disagreements count as training errors. The worker receives development traces only. It has no example filenames, domain identifiers, answer programs or confirmation labels.

The host independently evaluates the transitions, compares up to eight prior procedures with direct discovery and records the selected chain's digest before checking the withheld sequences. Previous procedures that overlap those inputs or source groups are excluded. Trial use requires an exact match on all training and withheld sequences, variation in training outputs and at most 64 newly learned states. Unknown transitions cause an abstention. The trace shows up to 64 steps and a call accepts up to 4,096 events.

Search is finite. A worker can consider up to 1,024 observed prefixes and 2,200 proposed merges in each order. Chains can contain up to four procedures. The representation supports finite memory and composition. It cannot infer arbitrary software, run generated Python or prove that a rule holds on every future sequence.

## Verify

An additional [regression test](tests/test_streams.py) generates seven finite-state processes with shuffled symbols, transitions and emissions. For each, the worker receives 70 traces of length 12. Only after learning does the test generate 40 traces of length 80. All 280 longer traces matched exactly in this fixed-seed check. These examples have deterministic, distinguishable outputs and cover a narrow class of processes.

From `07_Workspace`, run `python -B -m unittest discover -s tests -p test_streams.py`. The tests include a 960-event application, inconsistent examples, group overlap and withdrawal. With Playwright and Chromium, `python -B tests/native_browser.py` checks both example uploads, reuse and application in temporary projects at widths 1440, 390 and 320.
