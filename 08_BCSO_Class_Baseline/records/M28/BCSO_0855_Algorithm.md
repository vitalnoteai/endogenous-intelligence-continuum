---
id: BCSO:0855
label: Algorithm
module: M28
parent: Plan specification
constraints: A19, A31, A34, A35, A60
predicates: none
links:
  - BCSOR:005 BCSO:0859 | an algorithm is realized in a computation when a machine, a nervous system or a clinician executes its steps
  - BCSOR:118 BCSO:0273 | has member: the branch points of a clinical algorithm are decision rules (shockable rhythm or not)
  - BCSOR:118 BCSO:0409 | has member: a vasopressor titration rule is one executable step-set inside a shock management algorithm
  - BCSOR:064 BCSO:0244 | maps to: a measurement procedure written as finite, unambiguous executable steps is an algorithm (structural)
  - BCSOR:018 BCSO:0144 | an algorithm is guaranteed to terminate and be correct only for admissible inputs, stated as preconditions
  - BCSOR:066 BCSO:0213 | has boundary condition: the domain of admissible inputs outside which no output is guaranteed
---
# BCSO:0855 Algorithm

## 1. Identity
ID BCSO:0855, label Algorithm, module M28 Physical, Chemical & Information Foundations, release parent Plan specification (upper level), tier 2.
Release definition (RC-3.0 draft): "A finite, unambiguous specification of steps that transforms inputs into outputs and terminates for admissible inputs."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact: a plan specification whose steps are definite enough to be executed without judgment. Parent Plan specification fits; an algorithm is the subset of plans that are finite, unambiguous and terminating on admissible inputs. Its execution is a separate occurrent, Computation BCSO:0859. [authoring judgment]

## 3. Scope and distinctions
An instance declares its input domain, its output, its steps, and the condition under which it terminates. The adult cardiac arrest algorithm (rhythm check, shock if shockable, two minutes of CPR, adrenaline every 3 to 5 minutes), a computed early warning score, the Henderson-Hasselbalch calculation in a blood gas analyser, and a sorting routine are instances.
- Computation BCSO:0859: the process of executing an algorithm; the algorithm is the specification, not the run.
- Decision rule BCSO:0273: a mapping from evidence to choice; an algorithm may contain several decision rules plus loops and state.
- Titration rule BCSO:0409 (Tier 1): one adjustment law; it is an algorithm only if its steps, stopping condition and input domain are fully stated.
- Measurement procedure BCSO:0244: a plan for a measurement; it becomes an algorithm when every step is unambiguous and machine-executable (structural mapping).
- Intervention protocol BCSO:0418 (Tier 2, M09) and Care plan BCSO:0193: plans that leave clinical judgment open; test: can two executors given the same inputs reach different outputs? If yes, it is not an algorithm.
- Plasticity rule BCSO:0702 (Tier 2, M23): an update law; it maps to an algorithm when implemented.

## 4. Necessary conditions
- Finiteness of description: a finite list of steps.
- Definiteness: each step has one meaning for a given state (two executors given the same input produce the same trace, or, for a randomized algorithm, the same output distribution).
- A declared input domain and a declared output.
- Termination for every admissible input. A procedure that may run forever on admissible input is a semi-algorithm, not an algorithm in this sense.

## 5. Required attributes
- `id` and `version` (A35), `input_schema` with units (A34), `admissible_domain` (preconditions), `output_schema`, `steps[]` or reference to code, `termination_argument`, `determinism` (deterministic, randomized with seed policy), `complexity_bound` if known, `validation_record` (tests run, population), `source` (guideline or specification it implements).

## 6. Connections
- is_a Plan specification (release parent, upper level).
- realized in (BCSOR:005) BCSO:0859 Computation: execution of the steps by a device, a neural circuit or a person.
- has member (BCSOR:118) BCSO:0273 Decision rule: rhythm shockable, MAP below target.
- has member (BCSOR:118) BCSO:0409 Titration rule: noradrenaline up-titration step inside a shock bundle.
- maps to (BCSOR:064) BCSO:0244 Measurement procedure: structural mapping; the procedure is an algorithm when fully executable.
- constrained by (BCSOR:018) BCSO:0144 Precondition: admissible inputs (adult, pulseless, no do-not-resuscitate order).
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: inputs outside the admissible domain (paediatric patient for an adult algorithm).
- Incoming: Plasticity rule BCSO:0702 maps to Algorithm.

## 7. Domain profile bindings
Not warranted: an algorithm is a domain-neutral specification; clinical algorithms are identified by their guideline publisher and version, and software algorithms by their code repository, not by a terminology code.

## 8. Physiological exemplar
Clinical: the adult cardiac arrest algorithm branches on rhythm (shockable VF or pulseless VT versus asystole or PEA), cycles CPR in two-minute intervals with rhythm checks, and gives adrenaline 1 mg every 3 to 5 minutes; its inputs are rhythm and pulse, its outputs actions, and it terminates on return of spontaneous circulation or a decision to stop [S1, high]. Physiological: the blood gas analyser computes bicarbonate from measured pH and PCO2 by the Henderson-Hasselbalch equation, an algorithm with a closed-form step [S2, high]. Nervous systems are often described as executing algorithms, but which algorithm a circuit implements is an inference (Marr's algorithmic level), not an observation [S3, moderate].

## 9. Failure and pathophysiology
Algorithms fail by being applied outside their admissible domain (an adult dosing algorithm in a child), by a specification error (wrong unit in a step), by non-termination (a titration loop with no ceiling), or by drift between the written algorithm and what is executed (A35) [authoring judgment]. In general it is undecidable whether an arbitrary program halts on an input, so termination must be argued per algorithm, not checked in general [S4, high].

## 10. Observables and measurement
Execution trace (steps taken, branch outcomes), adherence to the algorithm (proportion of steps executed as specified), output agreement between executors, run time and memory as functions of input size [S5, high]. Clinical adherence is measured by audit of recorded actions against the algorithm. [authoring judgment]

## 11. Temporal behaviour
An algorithm is timeless as a specification; its execution has a duration (Computation). Clinical algorithms embed timers (two-minute CPR cycles, 3 to 5 minute adrenaline interval) [S1, high]. Versions change over time; each guideline revision is a new algorithm version (A35). [authoring judgment]

## 12. Clinical reasoning use
Question: given these inputs, what does the specified procedure output, and are the inputs inside its admissible domain? It makes a clinical pathway auditable and reproducible. Ignoring the class leads to treating a protocol that requires judgment as if it were deterministic, or to running an algorithm on a patient it was not designed for. [authoring judgment]

## 13. Intervention and pharmacological evidence
The adult advanced life support algorithm is a guideline recommendation built from graded evidence for each step (for example adrenaline timing and defibrillation for shockable rhythms) [Evidence: guideline] [S1, high]. Algorithmic vasopressor titration to a MAP target of 65 mmHg in septic shock follows guideline targets; the titration step itself is a specification choice [Evidence: guideline] [S6, high].

## 14. Non-biological realization
Programs, agent policies written as code, learned procedures frozen as model weights plus a decoding procedure [authoring judgment]. Mapping kind: identity/reuse; a clinical algorithm and a program are the same kind of object (Knuth's finiteness, definiteness, input, output, effectiveness) [S5, high]. Claims that a neural or cellular process implements a particular algorithm are structural or functional mappings at TM0 until validated.

## 15. Mathematical representation
A partial function f: D → O computed by a finite description, total on the admissible domain D_adm ⊆ D. Formalizations: a Turing machine that halts on every x ∈ D_adm [S4, high]; equivalently a finite state machine with unbounded memory, or a program in any Turing-complete language. Knuth's properties: finiteness (halts after a finite number of steps), definiteness, zero or more inputs, one or more outputs, effectiveness [S5, high]. Cost: time T(n) and space S(n) as functions of input size n, written with asymptotic notation O(·) [S7, high]. A randomized algorithm computes a distribution over outputs from a seed. Correctness: precondition P, postcondition Q, {P} f {Q} (Hoare triple). [authoring judgment]

## 16. Parameters and ranges
- adrenaline dose interval in the adult cardiac arrest algorithm | Δt_adr | 3 to 5 | min | [S1, high]
- CPR cycle length between rhythm checks | Δt_CPR | 2 | min | [S1, high]
- asymptotic time cost of comparison sorting, worst case | T_sort(n) | O(n log n) | comparisons | [S7, high]

## 17. Computational realization
An `Algorithm` artifact `{id, version, input_schema, admissible_domain, output_schema, steps or code_ref, termination_argument, determinism, validation_record}`. RT03 (ontology and profile resolver) binds the algorithm to the profile that names it; RT05 (semantic validator) refuses to run it on inputs outside the admissible domain or with incompatible units; RT08 (planner) composes algorithms into care plans; RT06 (event-sourced state store) records the version and trace of each run so that RT12 (provenance and replay) can reproduce outputs (A35, A60). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Algorithm in its source basis; algorithms supply the deterministic adapters that P013 ReplayValid replays, but appear there as versioned components rather than as predicate arguments.

## 19. Executable check
`check_algorithm(a, x)` refuses an algorithm with no declared admissible domain, no version, or no termination argument; it refuses to execute when input x violates a precondition (returning out-of-domain, not a guessed output) and refuses a step whose units are incompatible with its inputs.

## 20. Falsifier
If two conforming executors given the same admissible input and seed produced different outputs, or an execution on an admissible input failed to terminate, the specification is not an algorithm as defined and the record's classification of it is wrong.

## 21. Competency questions
- Is this patient inside the admissible domain of the algorithm being applied?
- Which version of the algorithm produced this recommendation, and can the run be replayed?
- Which steps of this protocol require judgment and therefore are not algorithmic?

## 22. Axiom bindings
- A19 Sequence semantics: the step order and dependencies of an algorithm are represented explicitly.
- A31 Boundary-condition obligation: the admissible input domain is declared.
- A34 Semantic determinacy: inputs, outputs and units are fully defined.
- A35 Version provenance: the algorithm version used in a decision is identifiable.
- A60 Executable validation: an algorithm claimed computable carries machine-testable checks.

## 23. Source register
- S1: Panchal AR, Bartos JA, Cabañas JG et al., 2020, Part 3: Adult basic and advanced life support: 2020 American Heart Association guidelines for cardiopulmonary resuscitation and emergency cardiovascular care, Circulation 142(16 Suppl 2):S366 to S468.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapter on acid-base regulation (Henderson-Hasselbalch equation); chapter/page to confirm.
- S3: Marr D, 1982, Vision: A Computational Investigation into the Human Representation and Processing of Visual Information, W.H. Freeman; chapter 1 (levels of analysis).
- S4: Turing AM, 1936, On computable numbers, with an application to the Entscheidungsproblem, Proceedings of the London Mathematical Society s2-42:230 to 265.
- S5: Knuth DE, 1997, The Art of Computer Programming, Volume 1: Fundamental Algorithms, 3rd edition, Addison-Wesley; section 1.1; page to confirm.
- S6: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S7: Cormen TH, Leiserson CE, Rivest RL and Stein C, 2009, Introduction to Algorithms, 3rd edition, MIT Press; chapters on growth of functions and sorting lower bounds; page to confirm.

## 24. Known gaps and limitations
Release finding: the why_needed note says Algorithm "generalises" measurement procedures BCSO:0244 and decision rules BCSO:0273, but neither is reparented under it and neither need be algorithmic (a decision rule may be a threshold with no steps; a measurement procedure may require judgment); the relation is better read as a structural mapping and membership, as linked here. "Terminates for admissible inputs" excludes deliberately non-terminating control loops (a monitor that runs until stopped); these are better modelled as an algorithm per cycle plus a process. Learned models are algorithms only together with their fixed weights and decoding procedure. Wanted link: Computational complexity BCSO:0874 (Tier 3) for the cost bound; State machine BCSO:0879 (Tier 3) as a formal model of an algorithm. Wanted relation: "implements / implemented by" between a guideline recommendation and an algorithm.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
