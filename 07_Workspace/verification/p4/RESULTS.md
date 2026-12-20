# P4 · What EIC learned from the instrument readings

**Passed under the two-AI review rule.** The [custodian](author/WITNESS.md) and [grading reviewer](review/P4_DECISION.md) each accepted the frozen run. They worked in separate directories on the same machine. This is evidence for a bounded engineering milestone.

The old stream kept what each node reported and dropped which other nodes it pointed to. This made two histories with opposite service decisions look identical. EIC located repeated contradictions, compared alternative ways to follow the links and wrote a rule for building a new comparison. It used a calibration reading to find which way to interpret the result. The decision was which of two feasible plans would cost less.

[Registered limits and tests](README.md) · [Frozen candidate](https://github.com/vitalnoteai/endogenous-intelligence-continuum/commit/f9e634f2e8034fe12019e2c08f8f2e5a77a86f17) · [Custody review](author/WITNESS.md) · [Independent scores](review/pooled.json) · [Paired results](assessment.json)

## What the tests measured

The three partitions contained 576 independent groups. Each group supplied three previous tasks, a fourth task with new column bindings, a diagnostic example and six larger unseen graphs. Counting both instrument polarities and both orders of the links gives 24 decisions per group. These repeated conditions test whether the result depends on presentation. They do not give 13,824 independent samples.

| Five-step service | Independent groups | EIC errors | Rule disabled | No calibration | Frequency model | Mean cost saved by enabling the rule |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Rail | 192 | 0 | 2,176 | 2,304 | 196 | 4.51 late minutes |
| Water | 192 | 0 | 1,870 | 2,304 | 220 | 2.89 kWh |
| Manufacturing | 192 | 0 | 2,012 | 2,304 | 340 | 3.76 late minutes |
| All decisions | 576 | 0 | 6,058 | 6,912 | 756 | Different units |

Each of the 11 methods made 13,824 decisions. The independent grader reconstructed 152,064 choices and checked every program it received. All 36 paired comparisons passed. The weakest one cleared the margin in 142 of 192 groups, above the required 121. Restoring the rule reproduced the complete decisions. The disabled variant kept earlier fixed procedures. Its median benefit over raw search was zero, though on average it retained a smaller benefit of 0.26 minutes on rail, 0.56 kWh on water and 0.29 minutes on manufacturing. The tests support a contribution from the learned rule. Earlier procedures also helped.

## What was supplied and what was learned

Engineers supplied the finite grammar, graph and service interfaces, general search and abstraction algorithms, calibration model, search budget and review procedure. The custodian chose the hidden mappings, scheduled costs, observations and answer keys. It ensured each training task had a unique program within a library of 540 possibilities. The three services have different operating constraints and graph distributions. They share one class of instrument problems.

EIC searched for compatible derivations and kept what the three earlier programs had in common. Where they differed it created typed blanks. On a new task it tested up to 18 complete programs, filling those blanks and relaxing coincident argument bindings when warranted. All 576 new programs differed from their own three parents. There were 227 distinct program bodies overall. Twenty tasks required relaxing a repeated binding. Reapplying the frozen [endpoint encoder](../../bridge/continuum/language/induction.py) loses the relevant edges. Access to links alone also left many errors. This separates a real loss at that interface from the search benefit of the new rule. The unrestricted primitive grammar could already express every target program.

For example, in the first group of partition A the new method followed each link twice, compared the response of the starting node with the response of the reached node for equality and counted the matches. The instrument calibration determined which plan the larger count supported. Other groups generated other comparisons. The [source programs](results/A/parents.json) and [submitted decisions](results/A/decisions.json) make that example inspectable.

The independent controls covered 26 diagnostic cases, 14 measurement decisions, all 540 programs on 24 independent graphs, reversed presentations, malformed inputs and exhaustion. [Diagnostic evidence](review/candidate-diagnostics.json) · [Interpreter evidence](review/candidate-interpreter.json)

## Reproduction

From the repository root, in the Python 3.14.3 workspace environment with local Git history, run `python -IB 07_Workspace/verification/verify_milestones.py`. It replays P1 through P4 and reconstructs each source and target method. Use `python -IB 07_Workspace/verification/p4/author/verify_custody.py --regenerate` to regenerate all three inputs. The review evidence is retired and public. Future confirmation requires fresh draws.

In the workspace, **Build a reasoning method** runs an example from the planning pilot. The instrument reading is an input. The workspace shows predictions and records their derivations. Use the saved review files for measured outcomes.
