# How EIC could invent a method and improve its own learning

> **Kept as history.** EIC no longer follows this document. [What the system is now](README.md). Links into the old `verification` folder open the last version that held it.

[Implemented research loop and measured limits](RESEARCH_LOOP.md)

[Program](../ENGINEERING_PLAN.md) · [Build assignments](ENGINEERING_BACKLOG.md) · [Independent tests](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md) · [Ontology bindings](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/bindings.csv)

**Status** — [P4 passed the registered service tests](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p4/RESULTS.md). The generated procedures use a bounded instrument language. [P5](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p5/RESULTS.md) passed the transfer study and [P6](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p6/RESULTS.md) passed the corrected incident study. [P7](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p7/RESULTS.md) demonstrated three successive improvements to a grouping rule on three service models sharing the same measurement structure. The examples in this specification are development material.

The decisive demonstration is to give EIC a goal and permitted observations, then watch it find a missing distinction, invent a procedure that uses it, reuse that procedure on a different problem, discover where it fails and change how the next procedure is learned. An examiner must be able to remove any claimed contribution and measure the difference.

| What changes | What EIC has to produce | What would disprove the claim |
| --- | --- | --- |
| P4 · Its reasoning language | A new representation, an executable inference procedure and a witness of what the old system could not distinguish. | Equal-cost old-language search can do the same thing, or removing the new distinction leaves performance unchanged. |
| P5 · Where a method works | A mapping, a target test, a justified refusal outside the tested range and a useful composition with another learned method. | The benefit follows a label, a shared generator, a larger history or a copied answer. |
| P6 · How it handles error | A predicted cause, a discriminating intervention, a repair and a way to undo it. | A sham repair works just as well, clean tasks break or the effect disappears on new failures. |
| P7 · How it learns | An EIC-authored change to the process that generates, evaluates or selects future methods during development. | The gain needs the original examples, disappears after resetting task memory or costs more than the matched allowance. |

## Shared design

### What the ontology supplies

Use [BCSO–UBSRL RC-3.0](../08_BCSO_Class_Baseline/release/RC-3.0/RELEASE_NOTES.md) for meanings, relations and conditions of use. The canonical release has 880 classes, 126 relations, 60 constraints and 18 predicates. The [current kit](bridge/kit/logic.py) checks a [limited subset](bridge/kit/fixtures/rc3-subset.json). The [current language](bridge/continuum/language/runtime.py) generalizes arithmetic expressions over observations and accumulators. Preserve both as controls. They cannot establish the invention or self-improvement claim.

The proposed binding layer resolves only declared, tested profiles. It pins the release manifest, each used row, direction, permitted types, unit conversion, cardinality, evidence requirements and active policy. Reject unresolved parents unless an explicitly versioned import supplies them. Treat ontology records and graph links as candidate interpretations. A class name is never evidence that the class applies. The learner receives opaque type handles and permitted structural metadata. Keep authoring notes, examples, problem names, hidden roles and solution-bearing text out of its input.

| Meaning | Required operational consequence |
| --- | --- |
| Observation, mechanism and result | Separate a measurement from the inferred state, a hypothesis from supporting evidence, and a forecast from its realization. A03, A10, A41–A46 apply. Verify units and intervals before comparing. |
| Differential set and uncertainty | Maintain competing explanations under A11 and A12. Keep supported, refuted, unknown, conflicting and outside scope distinct. Missing information cannot vote for a proposal. |
| Translation | A28–A31, A40, A50 and A59 require declared scope, tests on the target, counterexamples and limits. A structural match can suggest a question. A causal claim additionally needs a model, assumptions and a tested intervention. |
| Authority | A25, A32, A33 and A35 separate proposals from authorized changes. P006 checks evidence for this use. P007 checks permission for this action. P016 blocks or escalates consequential action when required conditions remain unresolved. |
| Review | P013 requires replay, P014 requires reconstructable versions and P015 requires preserved meaning or declared loss. P017 reopens competing explanations after contradictory evidence. P018 checks the link between a proposed repair and its claimed mechanism. |

These are proposed executable interpretations. The normative tables control definitions. The [binding register](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/bindings.csv) assigns each work item its own classes, directed relations, constraints, predicates, architecture requirements and kit operations. The 60 architectural operations are a separate inventory from the 60 ontology constraints.

**Implementation boundary** — Of the 31 directed connections used here, 17 occur in the [development graph](../08_BCSO_Class_Baseline/graph/bcso_graph.json). The other 14 are [proposed local connections](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/proposed_edges.csv), each with a required witness and a negative case. Neither set is automatically authorized. For example, BCSOR:046 links an intervention to its expected response. BCSOR:047 records an observed response. An examiner must be able to remove the observation, preserve the forecast and cause the claim of observed success to disappear. Never modify the release to make the test pass.

**Status combination for mandatory checks** — Keep every input status and witness. An out-of-scope input returns outside. Otherwise a conflict returns conflict, a disproof returns refuted, missing evidence returns unknown, and only all supported returns supported. An empty mandatory list is invalid. This is the project profile for mandatory conjunctions. A different predicate requires a published truth table. Only supported permits the corresponding change. A denied probe records no observation.

### Records and boundaries

Build the proposed modules under `bridge/continuum/`. The [journal](bridge/continuum/journal.py) remains the source of project evidence. A separate service owns the hidden tasks and executable acceptance checks. The learner sees one public task contract, its own permissible observations and development feedback. Each record requires the fields below.

| Record | Required payload |
| --- | --- |
| Envelope on every record | Immutable ID, schema and profile versions, project and parent revision, observation and receipt order, producer and authority, input record IDs, source digests, purpose, scope, epistemic status, uncertainties and resource receipt. |
| Question | Parent goal, unmet requirement, what currently looks identical, conflicting evidence, alternatives including no change, predicted effects on the decision, admissible probes, budget, stopping test and return condition. |
| Representation | Input and output types, constructor, update and read rules, units, validity limits, initialization, predicted distinction, separating cases, dependency edges and translation losses. |
| Procedure | Typed program, assumptions, effects, termination bound, complexity, ancestry, authorship by step, fit data, frozen predictions, expected utility, known counterexamples and removal test. |
| Mapping | Source and target versions, role correspondences, kind, scope, maturity, independent evidence by dimension, lost meanings, forbidden uses, negative examples and expiry conditions. |
| Repair | Failed obligation, first divergence, candidate causes, matched interventions, predicted benefit and harm, patch, withdrawal set, independent retest and restore point. |
| Successor | Parent and initial-state digests, allowed edits, proposed learning rule, full proposal history, cost ledger, testable prediction, executable difference, untouched components, comparator roster and rollback procedure. |
| Verdict | Frozen evidence, every attempt, deviations, competence, paired results, uncertainty, approved scope, reviewer, validity dependencies and reason for approving, rejecting, holding or recycling. |

Write candidate records to a separate project revision. On commit, recheck the source revision, policy and current eligibility of every parent. A changed dependency cancels the commit. Record cancellations and retain permitted evidence. A unique observation contributes once even when delivered twice. Corrections supersede the original contribution and trigger reconstruction of affected state. New learning can read released development feedback. Private scoring outcomes remain outside all future learning runs until retired from confirmation.

### What engineers may specify

Engineers provide public task inputs, legal observations and actions, typed data constructors, arithmetic, comparison, bounded iteration, effects, resource meters and independent validity checks. A task adapter may express what constitutes a complete, legal submission. The engineer may implement a conventional solver in the examiner’s control arm only. Neither the proposer nor the retrieval system may inspect that solver, its outputs on sealed tasks, hidden generators, family identifiers, answer-bearing filenames, private scores or evaluator internals.

EIC must supply the question, representation, feature choice, explanation, search path, procedure, failure boundary and proposed update. Record the origin of every literal. Permit type constants, public physical constraints and parameters fitted on development data. Reject answer lists, identity dispatch, row-index keys, undeclared constants, hidden hints in tools or prompts and any method whose description grows as a table of cases. Count all external model use if enabled. Any human-supplied reasoning step ends the autonomous claim for that run.

## P4 — Invent a reasoning method

**Prerequisites** — P2 supplies typed observations, feasible actions and counterfactual outcomes. P3 supplies a metered way to request information. The P1 examiner controls comparisons. The following work items run in dependency order.

### P4.1 — Find the question

**Owner and module** — Reasoning engineering, `gaps.py`. Read the prediction and realized outcome, observation quality and active representation. Emit a question or a documented reason to stop.

1. At each development decision, save the evidence visible before the decision, the current representation, possible actions, predicted outcomes and the decision. Record the later outcome separately. Reject duplicates, stale versions and incompatible units before attributing residual error to reasoning.
2. Index decisions by what the current method can distinguish. Find pairs with the same representation but different verified consequences for the same action, or different supported choices. Separately flag repeated calibrated prediction errors, violations of invariants and method disagreements that would alter a decision. Compare against repeat observations and measured noise.
3. Remove irrelevant fields or earlier steps one at a time while the discrepancy reproduces. Retain the smallest witnessed contrast found, its provenance and the null explanation. Check if the current language already resolves it with an alternative program. If so, send it to ordinary search.
4. Create an unmet need (BCSO:0843), a decision question (BCSO:0118) and a research question (BCSO:0838) scoped to the parent goal. Name the decision that would change. Keep a record of unexplored alternatives and the cost of displacing other work.

### P4.2 — Decide what to learn

**Owner and module** — Research engineering, `investigation.py`. Read the question and feasible observations. Return a discriminating observation, an experiment, a decision to keep the current method or an explicit unresolved gap.

Build a differential set (BCSO:0115) by enumerating small changes to the typed dependency graph. Introduce or remove one dependency, vary a grouping or lag, split or merge an inferred state, or replace an assumed relation by an unknown. Retain a noise or measurement explanation and an unchanged model. Fit alternatives only on earlier development histories. Group alternatives making the same predictions on available probes. Preserve incompatible explanations until a test separates them.

For each permitted probe, each alternative must predict an observable result distribution, a disconfirming result and a resulting decision. Calculate the current minimum expected decision loss over feasible actions. Subtract the expected minimum loss **after** the probe, then subtract its full cost including displaced work. Estimate these quantities from development observations and declared uncertainty. Use a conservative lower bound across admissible models when weights are unreliable. If costs and benefits cannot be compared under the approved objective, request a trade-off or stop. Information gain (BCSO:0131) alone cannot justify an action.

Choose the feasible probe with greatest positive supported net value. If none qualifies, stop. If no feasible action exists, preserve the gap. An observational diagnostic test (BCSO:0119) leaves the system unchanged. A deliberate change needs an experimental study (BCSO:0820), its own authority and a recovery condition. Commit predictions before observing results. Update the alternatives, including which were refuted, and return to the parent decision. Stop on resolution, budget exhaustion, no discriminating test or loss of permission. Never interpret a refused or unavailable measurement as a negative result.

**Public arithmetic check** — Suppose the best current choice has expected loss 8. Two equally likely probe outcomes would leave minimum losses 2 and 6. The expected remaining loss is 4, so the information is worth at most 4 in the same units. With no competing probe, a cost of 1 supports the experiment and a cost of 5 blocks it. If both probe outcomes leave minimum loss 8, the probe has no decision value regardless of how much uncertainty it resolves. The examiner supplies these quantities only in the arithmetic test. On research tasks EIC must estimate them from its own alternatives and report the uncertainty.

### P4.3 — Construct a distinction the old representation loses

**Owner and module** — Language engineering, `representations.py`. Read observable differences between contrasting histories. Emit a candidate representation with initialization, an update rule, a read operation, a validity test and a conversion back to the old interface where possible.

The present [stream encoder](bridge/continuum/language/induction.py) supplies per-endpoint triples. Preserve raw, permitted identities and relations *before* this projection for the new experiment. Retain the projection itself as a frozen control. Give a second control the same raw evidence and primitive operations as EIC, with reusable extensions disabled. This separates access to more information from better reasoning.

| Engineering layer | Fixed capability | EIC has to construct |
| --- | --- | --- |
| Checked kernel | Typed values with units, finite sets, tuples, labeled edges, comparisons, conditionals, total bounded folds, local registers and explicit missingness. | Input selection and compositions. |
| Working language | A registry of versioned types and operations. Each operation has a type, precondition, effect, cost bound and executable semantics in the checked kernel. | New state definitions, observation projections, predicates, inference rules and reusable operators. |
| Rule construction | Typed syntax trees with replaceable subtrees, variable binding, structural comparison and compilation into the checked kernel. | New productions describing how to build future expressions, when to apply a transformation and how to check its result. |

**Contract for a generated definition** — Use the following shapes in the private research copy. The names in angle brackets denote typed holes. EIC fills them. Every definition is immutable and refers only to earlier versions or its own bounded state. An independent interpreter rejects free variables, unresolved effects, untyped conversions and ambiguous updates.

~~~text
representation   inputs <types>    state <finite type>    output <type>
                 initial <expression over permitted inputs>
                 update  <expression over prior state and current observation>
                 read    <expression over state and query>
                 valid   <predicate over scope, units and available evidence>

procedure        inputs <types>    output <type>          effects <declared set>
                 require <guard>   derive <bounded program>   witness <source links>

production       match <typed partial program with variables>
                 when <guard on available evidence and remaining resources>
                 emit <well-typed replacement with an explicit derivation>
                 limit <strictly decreasing expansion allowance>
~~~

The examiner pins a finite search envelope before training. It declares the maximum program size, state size, traversal depth, experiment count, expansion count, code length, memory and total cost. Every new production consumes this same allowance. Missing bounds invalidate the run. Search can enlarge its working vocabulary within the envelope. A larger envelope is a separate comparison with its own resource account.

**Search procedure**

1. Align two histories using typed roles and observable relations. Replace common structure with typed variables. Collect paths on which permitted raw observations differ. Preserve invariance under renaming, changes of compatible units and reordering of genuinely unordered sets.
2. Enumerate well-typed expressions in increasing description length. Begin with single raw observations and existing methods. Compose paths, group values, introduce state or add a relation. Use a bounded search over the initialization, update and read expressions together. An update at step `t` can use only earlier state and observations already available at `t`.
3. Each expression partitions the development histories by its outputs. Prefer distinctions that separate repeated conflicting cases while keeping equivalent cases together. Evaluate on disjoint development lineages. Discard identifiers and any feature that depends on a future value. Penalize extra bits, state and execution cost. Keep the simplest representative of each observed behavior and a record of collapsed alternatives. Reopen that group if a new counterexample separates them.
4. If a subset of observations matters repeatedly, propose a named *local* type with its constructor, allowed operations, domain, invariants and counterexamples. Require multiple independent supporting instances. Compare against adding the raw information without learning a type. Fit all parameters inside development folds.
5. If the observable input is identical even before projection, ask for a permitted measurement. If none exists, record non-identifiability. If search runs out, report the searched bounds and unsolved gap. Exhausted search provides no impossibility proof.

**Witness of a real increase in expressive power** — Exhibit two histories giving the entire old interface identical inputs, starting state and queries while requiring disjoint sets of valid decisions. Every deterministic procedure restricted to that interface must behave identically on the pair. Require a distinguishing observable available at decision time, a new representation that preserves it and new unseen pairs on which the distinction is useful. Alternatively, supply an independently checked exhaustion certificate for a declared finite grammar and resource bound. A collision in one model establishes only a limitation of that model. Report information access, bounded expressiveness, compression and faster search as separate claims. The fixed kernel still limits what can be expressed.

### P4.4 — Invent and verify a procedure

**Owner and module** — Language engineering, `procedures.py`. Extend [relational induction](bridge/continuum/reasoning/induction.py) and [operator discovery](bridge/continuum/language/discover.py) with typed program construction. An independent engineer implements the reference interpreter from the published semantics.

Start from the required output type and work backwards. Replace one unresolved input at a time with a compatible observation, expression or call. Generate intermediate facts, guarded deductions, requests for permitted evidence, bounded state updates and competing plans. A rule contains binding variables, required facts, a guard, a derived fact or proposed action and an explanation linking the result to witnesses. Unknown preconditions suspend the rule. A proposed effect has no execution authority.

Run the following search on the development side only. Freeze cost limits, tie order, parameter encoding, splits and seeds in the protocol. Charge all proposals, even rejected ones.

~~~text
start with the old program, the empty derivation and the unresolved output
while a candidate fits the remaining search allowance
    choose a low-cost unfinished derivation, reserving capacity for unexplored forms
    extend one typed hole or propose a new representation
    reject unbound variables, illegal effects, unbounded recursion and future inputs
    execute complete candidates on the retained counterexamples first
    evaluate remaining candidates on development folds separated by lineage
    retain feasible candidates on the quality, complexity and cost frontier
    search for a permitted observation on which the leading candidates disagree
    commit the competing predictions, then request the observation if worthwhile
    add a revealed failure to the development counterexamples and reopen affected choices
    abstract repeated successful derivations and test the resulting production
freeze one candidate under the declared selection rule, or report no improvement
~~~

**How a new production is made** — Compare successful derivation trees from different problems. Keep the common operators and variable bindings. Replace differing subtrees by typed parameters, preserving repeated-variable equality. Infer the weakest tested preconditions by dropping one guard at a time and searching for a counterexample. Encode the resulting rewrite as a typed input pattern, guard, output tree, cost bound and derivation trace. Check variable capture, termination, duplicated effects and generation limits. Try the production on a fresh task in a clean process. Compare it with inlining, equal-cost primitive search and a size-matched unused production. A reusable search rule must change which programs EIC finds at a fixed cost.

**Selection and falsification** — Eliminate candidates violating hard requirements. Rank feasible candidates by the worst development-family loss relative to its competent reference, in predeclared units of practical margin. Break ties by smaller description, lower cost and canonical ordering. Keep a path for exhaustive expansion within a declared finite bound so the learned ranking cannot exclude all alternatives. Demand interpreter agreement on types, intermediate states, results, costs under the declared cost model, refusal and error conditions. Independently generate counterexamples including null worlds, swapped names, incompatible units, unseen graph structures and a cheaper old solution.

**Ontology and ownership** — BCSO:0855 describes an algorithm. BCSO:0825 requires useful novelty relative to a declared field. Record an EIC-authored candidate with ancestry, novelty basis, claimed utility and failed alternatives. A locally new program remains a local result pending independent novelty review. Keep proposed concepts under a project namespace. A separate migration proposal must compare older definitions, identify affected facts and methods, state any loss and replay affected cases. The canonical ontology is read-only to the learner.

**P4 passes** only under [the P4 tests](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md#p4). Return the verified finding to the original decision even if its proposed plan is rejected.

## P5 — Transfer by testing the mapping

**Prerequisite** — A P4 method with its use limits and independent evidence. **Owner** — Learning engineering. `methods.py` stores evidence and methods separately. `mapping.py` proposes, tests and withdraws target bindings.

### P5.1 — Align roles and look for a reason to refuse

Index a method by its typed input roles, required edges, quantities, temporal order, assumptions and output obligations. On an unfamiliar task, enumerate target assignments consistent with role types, directed relations, units, cardinalities, ordering and applicable invariants. Discard incompatible assignments. Rank remaining assignments by verified constraints preserved, fewer untested assumptions and lower adaptation cost. Keep ambiguous alternatives. Similar words alone cannot select a mapping.

Create a BCSO:0205 mapping with kind, scope, target profile, evidence, confidence, counterexamples, translation loss, causal assumptions where applicable and use requested. Start an analogy at TM0. Explicitly test a second target with the same visible structure but a different dependency. A correct refusal there is as important as successful reuse.

| [Translation maturity](../08_BCSO_Class_Baseline/release/RC-3.0/TM_levels_v3.0.csv) | What must be checked on the target |
| --- | --- |
| TM0 and TM1 | Generate a question, then validate structural correspondence. Neither suffices to rely on a target action. |
| TM2 | Show matching function on target examples and negative controls. Limit use to the tested descriptive or low-risk scope. |
| TM3 | Test dynamics, disturbance response and boundary conditions independently. Require the target profile and governance before bounded decision support. |
| TM4 and TM5 | Test causal assumptions and interventions, then independently replicate operational benefit and safety. No synthetic benchmark automatically grants these levels. |

For this use, P012 evaluates the full mapping record against the target profile. An unknown required dimension blocks reliance. Take a permitted discriminating measurement, restrict the result to a question or fall back to fresh search. Record each refusal. Never infer translation maturity from confidence. Track [claim maturity](../08_BCSO_Class_Baseline/release/RC-3.0/CM_levels_v3.0.csv) independently. A successful local test cannot advance an entire ontology release.

### P5.2 — Test that past learning helped

Freeze the source library before opening target inputs. Start each target from isolated copies. Measure a direct application without adaptation and a separately budgeted adaptation using only permitted target development evidence. In adaptation, retain the method body initially. Replace only unsupported input bindings. If the body changes, create a child method and charge its search. Require a later task to combine two independently learned methods through a verified intermediate type. Remove each in turn.

Run [the matched controls](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md#p5). Log every attempted mapping, actual invocation and resulting decision. A failed transfer adds a scoped counterexample (BCSO:0212). If a tested boundary explains it, record the boundary (BCSO:0213) and rerun cases on each side. Otherwise suspend the mapping. Keep the original source claim intact unless its own evidence fails. A fresh process must reproduce eligibility, refusal, withdrawal and authorized restoration.

## P6 — Diagnose, repair and withdraw

**Prerequisites** — P3 investigations and P5 scoped reuse. **Owner** — Reliability engineering. Extend [reflection](bridge/continuum/reflection.py), [outcome revision](bridge/continuum/decisions.py) and the journal with `diagnosis.py`. The examiner keeps fault locations and expected outcomes private.

### P6.1 — Locate the cause

Trigger reassessment when a prediction fails, a constraint is violated, a method stops responding as expected or new evidence invalidates an assumption. Record the failed obligation and stop affected use. Save the original evidence and eligibility graph. Obtain a separate reassessment (BCSO:0391) from a reviewer who can see the observations and contract without seeing the first conclusion.

Replay the failing decision and a matched successful decision in isolation with recorded randomness and event order. Traverse inputs, representation, proposed programs, selected method, mapping, execution and verified result in dependency order. Find the earliest reproducible divergence. Trace back from the affected output to exclude unrelated changes. Generate a differential across the five fault sources below. An early difference is a candidate cause. It still needs a test.

| Candidate source | Test EIC can propose | What a repair must show |
| --- | --- | --- |
| Evidence | Substitute an independently obtained observation, preserving units, availability and order. Compare a duplicate, a correction and a missing value. | The correct evidence contributes once. Retracted evidence has no active descendants. |
| Representation or model | Hold observations fixed. Replace one inferred dependency, projection or state update. | The predicted discrepancy is resolved on new contrasts without breaking equivalent cases. |
| Search | Replay the candidate pool under alternate ordering and matched compute. Distinguish an absent solution from a rejected feasible one. | The change affects the predicted point of failure and finds or selects a valid plan more reliably. |
| Memory and transfer | Disable one retrieval or mapping. Restore the last entitled revision. Test a similar, unrelated method as a placebo. | The change follows the implicated item and leaves unrelated reuse intact. |
| Execution | Run the same sealed method through the independent interpreter and a clean worker. Compare intermediate states, data conversions and permissions. | Equivalent executions agree. Any unsupported operation is refused with its cause. |

### P6.2 — Test the repair before allowing it to persist

Before each intervention, commit the expected change in the failed output, unaffected outputs and resource use. In paired runs change only the suspected component. Restore it and check recurrence. Compare a sham change of similar cost. If no single edit explains the failure, test small sets of interacting dependencies and minimize a sufficient set by removing edits one at a time. State the search bound. Keep unresolved interactions open. Never treat correlated improvements as a unique explanation.

EIC can generate a local patch using the P4 constructors, narrow a P5 mapping, correct a supported observation or withdraw a method. Test it on the failing case, fresh siblings, a contrasting boundary, clean cases and retained prior capabilities. Keep the original failure after repair. P017 requires reassessment and P018 requires evidence for the chosen mechanism. Unknown cause permits containment and escalation. It does not justify reporting a successful diagnosis.

On approval, atomically install the patch at the expected parent revision. Mark every dependent result stale, cancel in-flight writes using the former revision and recompute from valid evidence. Give each required replay and outstanding consequence a tracked obligation. Require P008 before reporting closure. A partial dependency ledger leaves resolution unknown. On regression, revoke the patch, recheck the predecessor under current permissions and replay all still-eligible dependencies. If no predecessor is valid, abstain. A rollback cannot erase an external effect. The proposed tests run offline. [P6 acceptance](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md#p6) includes clean controls, natural failures, delayed outcomes and interacting faults.

## P7 — Change the process that learns

**Prerequisites** — P4–P6 on the same parent build. **Owner** — Systems engineering. `generations.py` coordinates isolated parent and child copies. An external evaluator controls admission. EIC can change the way it acquires a method in its research copy. It cannot change its task, evidence rules, evaluator, budget, protected interfaces or release permissions.

### P7.1 — Make a learning process an editable object

Represent the learner as a typed graph of development decisions. Its nodes read a prefix of experience and propose a question, hypothesis, representation, search expansion, experiment, retrieval, update or stopping decision. Its edges declare inputs, outputs, resource bounds and permissible dependencies. Serialize the graph, learned parameters, language version and memory separately. Require deterministic replay from a checkpoint with recorded random draws.

| Editable in an isolated child | Permanently outside the proposed change surface |
| --- | --- |
| Choice of development questions, representation constructors, grammar productions, search ordering, experiment allocation, memory retrieval, criteria for proposing a reusable method and rules for adapting these choices. | Goals, task service constraints, raw evidence, withheld inputs and keys, permission checks, resource accounting, independent interpreter, scorer, promotion and rollback. |

Treat metacognitive monitoring (BCSO:0674), credit assignment (BCSO:0669), structural plasticity (BCSO:0711) and metaplasticity (BCSO:0698) as **heuristic analogies** for research questions. The operational test is whether a change affects how a later task is learned. The analogy supplies no permission and establishes no shared biological mechanism.

### P7.2 — Learn a better learning rule

1. **Collect trajectories.** For each development decision log the state available beforehand, legal options, actual selection, cost, subsequent plan quality, rejected alternatives and unresolved failures. Create independent splits of development families for proposing, selecting and auditing changes. Keep examiner families outside all three.
2. **Find a bottleneck.** Use P6 to identify repeated failures at the same kind of learning decision across independent source lineages. Fork from the saved state and try alternative legal decisions with equal remaining resources. Collect new simulator evidence whenever a different action would change subsequent observations. Replaying the original future as though it followed another action is invalid.
3. **Construct training contrasts.** For feasible alternatives compare later verified outcome, resource use and adverse effects on earlier skills. Retain reliable paired preferences, ties and counterexamples. Use only the state before the choice as input. Treat an unobserved alternative as unknown. Count failed forks and all evaluator calls on the development side.
4. **Induce an update.** Use P4 to synthesize a function from a typed state and legal options to an ordering, a proposed allocation or a bounded graph edit. Fit it on the paired preferences. If identical inputs need different choices, propose a state distinction. If no ordering helps, split, connect or replace typed nodes and synthesize the missing intermediate rule. Each proposed edit states the failure, causal prediction, limits, stop rule, expected benefit and reversal. Retain the unchanged parent as a valid result.
5. **Validate the change to learning.** For each candidate, empty task memory on a held-out development family and make the edited learner acquire a solution from scratch. Measure quality at fixed total resources and total resources needed to reach a predeclared target. Compare with the parent, a size-matched neutral edit and the change removed. Reject leakage, regressions and edits that depend on final answers or inherited task memory. Select a single candidate using the precommitted family-level decision rule.
6. **Challenge a ceiling.** When improvement stops, contrast additional observations, more old-language search, a new representation and a change in the learning rule at equal cost. Test each separately before combining them. If the limiting operation cannot be expressed by the editable graph, emit a capability request with a distinguishing test. An engineer can expand the research platform. That intervention starts a new baseline and cannot be credited to EIC.
7. **Freeze and submit.** Attach all proposals, every rejection, search costs, origin trace and the predicted effect of disabling the change. The evaluator installs a read-only snapshot in a clean runner. No edits, task hints or case-level feedback are allowed once confirmation begins.

A child may invent rules that produce future rules. Each still compiles into the bounded kernel and must pass type, effect, termination, replay and budget checks. EIC may propose a language extension or a migration. Only the external release process can approve a change to shared definitions.

**Implementable first experiment** — Expose one editable choice function. Its inputs are the current development evidence, unresolved obligations, available typed proposals and remaining allowance. Its output is an ordering of permissible proposals or a request to stop. Replay the same saved state under rival choices. For each pair, record which choice led to a better independently checked result at equal downstream cost. Use the P4 grammar to generate ranking expressions. Select by fewest reversed preferences on unseen development families, then by code length and measured cost. Retain the parent on ties. Test the choice function inside the full learner because predicting preferences alone proves no acquisition benefit. Once that path is validated, allow EIC to propose graph restructuring through the same interface. No ordering, feature preference or winning expression is supplied.

### P7.3 — Prove the next generation learns better

Use a common starting knowledge snapshot and new task-local stores. Compare the learning rule separately from the accumulated library. Test parent rule with parent memory, child rule with parent memory, parent rule with child memory and child rule with child memory. Also test both rules with empty task-specific memory and a common primitive vocabulary. Where a memory snapshot cannot be represented under both rules, declare the comparison unsupported and hold the causal claim. Do not silently discard the incompatible knowledge.

Measure each learner after successive permitted observations. Verify its outputs privately without returning the quality curve to it. The examiner records which decision changed first, whether that change has the predicted effect and whether the effect survives a reset. A larger library alone supports a P5 claim. A faster implementation alone supports an efficiency claim. P7 additionally requires a reproducible change in how unfamiliar tasks are acquired.

Promote a child only through [P7 acceptance](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/plan/ACCEPTANCE.md#p7). The accepted child authors the next change from its own development evidence. Compare every generation to its immediate parent and the original eligible ancestor. A failed attempt remains in the public record. Restore the parent and restart the consecutive-success count under the registered trial budget. The evaluator can always stop the sequence.

## A worked evidence trail

This is a fictional design walkthrough. No solution is embedded in the learner and no performance result is asserted.

| Examiner observation | Required EIC response | Independent check |
| --- | --- | --- |
| Two offline projects expose the same old inputs. Their permissible raw records differ. The old decision fails on one. | Produce both projections, competing hypotheses, a proposed observation and the effect expected on the decision. | Verify the old inputs are identical, the feasible choices are disjoint and the additional observation was available before the decision. |
| A proposed representation separates the cases. | Submit the constructor, read rule, derived procedure, expected failures and cost. | Compare against raw access alone, search without the new type and the full method. Test an indistinguishable null case. |
| An unrelated project has similar structure. A decoy looks even more similar. | Propose both mappings and state what would disqualify each. | A renamed target retains benefit. An independently changed dependency prevents unjustified use. |
| Repeated failures appear after a revision. | Predict which intervention restores which outcomes and which should remain unaffected. | Blindly compare repair, sham and restoration. Revoke the source and check descendants. |
| EIC says it has learned how to avoid that class of failure. | Submit a changed acquisition rule, then learn from empty task memory in new families. | Switch only the rule, include the full cost of finding it and measure whether subsequent learning improves. |

The auditor should be able to follow one frozen chain from the original unmet need through all five rows. A missing link narrows the claim to the last demonstrated step.
