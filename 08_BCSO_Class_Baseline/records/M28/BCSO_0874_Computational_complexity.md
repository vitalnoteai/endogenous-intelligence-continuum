---
id: BCSO:0874
label: Computational complexity
module: M28
parent: System quality
constraints: A31, A34, A39, A60
predicates: none
links:
  - BCSOR:117 BCSO:0855 | quality of: an algorithm has a time and memory complexity, the growth of its cost with input size, e.g. O(n log n) for comparison sorting
  - BCSOR:117 BCSO:0494 | quality of: the optimization problem behind scheduling, test sequencing or treatment planning has an intrinsic complexity class (many are NP-hard)
  - BCSOR:025 BCSO:0227 | the time cost of running a computation contributes to the latency of any decision or control loop that waits for it
  - BCSOR:025 BCSO:0487 | the time, memory and energy a computation needs contribute to its cost, whether paid in hardware, clinician time or metabolic energy
  - BCSOR:066 BCSO:0213 | has boundary condition: complexity classes describe asymptotic worst-case growth on a declared model of computation; they do not give run time for a particular input size
---
# BCSO:0874 Computational complexity

## 1. Identity
ID BCSO:0874, label Computational complexity, module M28 Physical, Chemical & Information Foundations, release parent System quality, tier 3.
Release definition (RC-3.0 draft): "The growth of time, memory or energy required by an algorithm or problem as a function of input size."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quality of an algorithm (how its resource use grows) or of a problem (the growth for the best possible algorithm). Parent System quality fits loosely: the bearer is usually an information artefact (an algorithm, a problem specification) rather than a system, and for a physical system computing (a brain, a device) it is a quality of the computation it performs. The record keeps algorithm complexity and problem complexity as two declared readings. [authoring judgment]

## 3. Scope and distinctions
An instance names the bearer (algorithm or problem), the resource (time steps, memory, energy, queries), the input-size measure n, the case (worst, average, expected), the model of computation, and the growth function or class: "exact inference in a general Bayesian network: NP-hard in the number of variables" [S3, high]; "Dijkstra's shortest path with a binary heap: O((V + E) log V)" [S1, high].
Confusable classes:
- Cost BCSO:0487: the resources actually consumed in one run or one programme; complexity is how cost scales with input size.
- Latency BCSO:0227: elapsed delay; depends on complexity, input size and hardware together.
- Algorithm BCSO:0855: the bearer of algorithm complexity.
- Computation BCSO:0859: the process; its realized cost is one sample of the complexity function.
- Efficiency BCSO:0323: output per input resource at a given scale, not growth with problem size.
- "Complexity" in systems science (many interacting parts, emergent behaviour): a different sense, recorded under Emergent property BCSO:0280 and network classes, not here.

## 4. Necessary conditions
- A declared bearer (algorithm or problem) and resource.
- A declared measure of input size.
- A growth function or class over input size; a single run time is not a complexity.

## 5. Required attributes
- `bearer_ref`, `reading` (algorithm or problem), `resource` (time, space, energy, queries), `input_size_measure`, `case` (worst, average, expected, amortized), `model_of_computation` (RAM, Turing machine, circuit), `growth` (big-O or class: P, NP-hard, PSPACE, EXPTIME), `constants_known` (yes/no), `practical_limit` (largest n solvable within a stated budget, with hardware).

## 6. Connections
- is_a System quality (release parent; loose fit, see field 2).
- quality of (BCSOR:117) BCSO:0855 Algorithm.
- quality of (BCSOR:117) BCSO:0494 Optimization process: intrinsic problem complexity.
- contributes to (BCSOR:025) BCSO:0227 Latency.
- contributes to (BCSOR:025) BCSO:0487 Cost.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: asymptotic, worst case, model of computation.

## 7. Domain profile bindings
Not warranted: computational complexity is a domain-neutral property of algorithms and problems; complexity classes are mathematical objects with no clinical or biological terminology codes.

## 8. Physiological exemplar
Diagnostic search: choosing an optimal sequence of binary tests to identify one of many hypotheses (constructing an optimal decision tree) is NP-complete [S4, high], and exact probabilistic inference in a general Bayesian network is NP-hard [S3, high]; with 10 candidate tests there are 10! = 3,628,800 possible orderings, so neither clinicians nor software search them exhaustively and both use heuristics (most informative test next, protocols) [authoring judgment]. Biological computation is energy-limited: the human brain uses about 20 % of resting oxygen consumption at about 2 % of body mass [S5, high], and most of that energy goes to signalling [S6, moderate], so the metabolic cost of a neural computation scales with the number of spikes and synaptic events it needs [S6, moderate].

## 9. Failure and pathophysiology
Reasoning fails when an exact method that is fine for small cases is scaled up (exhaustive differential search, exact Bayesian network inference, brute-force scheduling of operating theatres) and time runs out before a decision; and when heuristics adopted for tractability are forgotten, so their answers are treated as optimal [authoring judgment]. Cognitive load: tasks whose demands grow combinatorially (tracking many interacting drug doses) exceed working memory, which favours checklists and decision support [authoring judgment].

## 10. Observables and measurement
Analytic: proof of an upper bound (algorithm) or of a hardness result by reduction (problem) [S1, high] [S2, high]. Empirical: run time and memory at several input sizes, fitted on a log-log plot for polynomial growth or a log-linear plot for exponential growth; the fit describes the tested range only [authoring judgment]. Energy: measured joules per operation on hardware, bounded below by Landauer's limit per erased bit for logically irreversible steps [authoring judgment].

## 11. Temporal behaviour
Complexity is a static property of the algorithm or problem; realized run time changes with input size, hardware and implementation. Time-critical decisions convert complexity into a deadline: if the computation's time at the actual n exceeds the decision horizon BCSO:0231, an approximate method is required. [authoring judgment]

## 12. Clinical reasoning use
Question: can this reasoning or planning task be solved exactly in the time available, or must it be approximated? It explains why protocols, triage rules and greedy test selection exist, and why decision support must declare when it switched from exact to heuristic answers. Ignoring it produces systems that work in demonstration and stall on real case mixes. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: computational complexity is a property of algorithms and problems; no drug or clinical procedure acts on it, and its practical effects are handled by algorithm design and decision support.

## 14. Non-biological realization
Inference cost of a model as a function of input length (for example quadratic attention cost in sequence length for standard transformers), tractability of planning in Markov decision processes, and worst-case run-time guarantees in safety-critical schedulers [S7, moderate] [authoring judgment]. Mapping kind: identity/reuse for algorithmic complexity in engineered systems (the same mathematical object); structural for biological "computation cost" claims, which need a declared model of computation, TM0.

## 15. Mathematical representation
Time function T(n) = number of elementary steps for input size n under a declared model. Big-O: T(n) ∈ O(f(n)) iff there exist c > 0 and n0 with T(n) ≤ c·f(n) for all n ≥ n0; Ω and Θ give lower and tight bounds [S1, high]. Classes: P (polynomial time), NP (polynomial-time verifiable), NP-hard (every NP problem reduces to it in polynomial time), PSPACE, EXPTIME [S2, high]. Comparison sorting needs Ω(n log n) comparisons in the worst case [S1, high]. Exact inference in a general Bayesian network is NP-hard; in a polytree it is linear in network size [S3, high]. Solving a finite Markov decision process by linear programming is polynomial in the number of states and actions [S7, moderate].

## 16. Parameters and ranges
- orderings of 10 candidate tests | N_order_10 | 3,628,800 | count | [authoring judgment]
- comparison-sort lower bound | T_sort | Ω(n·log n) | comparisons | [S1, high]
- brain share of resting oxygen consumption, adult | f_brain_O2 | about 20 | % | [S5, high]

## 17. Computational realization
A `ComplexityProfile` attached to each algorithm or reasoning service `{bearer_ref, resource, input_size_measure, case, model, growth, practical_limit}`. RT08 (planner) checks the profile against the decision horizon before choosing an exact or approximate method; RT07 (reasoning engine) records when it falls back to a heuristic and marks results as approximate; RT05 (semantic validator) refuses a claim of optimality for a result produced by a declared heuristic. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Computational complexity in its source basis; it constrains how predicates are evaluated in time, which is a runtime design concern, not a predicate argument.

## 19. Executable check
`check_complexity(c)` refuses an instance with no input-size measure or model of computation, a single run time offered as a complexity, a worst-case class claimed from average-case timing, and an "optimal" label on output from a method whose profile says heuristic.

## 20. Falsifier
If a polynomial-time algorithm were found for an NP-hard problem cited here (which would show P = NP), or if the claimed growth of an algorithm were contradicted by a proof or by run times growing faster than the bound across a wide range of inputs, the record's statements would be wrong.

## 21. Competency questions
- Can this diagnostic search or schedule be solved exactly before the decision deadline?
- Is this result optimal, or the output of a heuristic adopted for tractability?
- How does the energy or time cost of this computation grow with the number of variables?

## 22. Axiom bindings
- A31 Boundary-condition obligation: asymptotic, worst-case and model-of-computation limits are stated.
- A34 Semantic determinacy: resource, case and input-size measure are declared.
- A39 Model-error allowance: heuristics adopted for tractability are marked as approximate.
- A60 Executable validation: the complexity profile is checked against the decision horizon before execution.

## 23. Source register
- S1: Cormen TH, Leiserson CE, Rivest RL and Stein C, 2009, Introduction to Algorithms, 3rd edition, MIT Press; chapters on growth of functions, sorting lower bounds and shortest paths; page to confirm.
- S2: Arora S and Barak B, 2009, Computational Complexity: A Modern Approach, Cambridge University Press; chapters on P, NP and NP-completeness; page to confirm.
- S3: Cooper GF, 1990, The computational complexity of probabilistic inference using Bayesian belief networks, Artificial Intelligence 42(2 to 3):393 to 405.
- S4: Hyafil L and Rivest RL, 1976, Constructing optimal binary decision trees is NP-complete, Information Processing Letters 5(1):15 to 17.
- S5: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapter on cerebral blood flow and brain metabolism; chapter/page to confirm.
- S6: Attwell D and Laughlin SB, 2001, An energy budget for signaling in the grey matter of the brain, Journal of Cerebral Blood Flow and Metabolism 21(10):1133 to 1145.
- S7: Papadimitriou CH and Tsitsiklis JN, 1987, The complexity of Markov decision processes, Mathematics of Operations Research 12(3):441 to 450.

## 24. Known gaps and limitations
Release finding: the parent System quality fits poorly; algorithm and problem complexity inhere in information artefacts (an algorithm, a problem specification), so a quality-of-information-artefact parent, or Quality with BCSOR:117 to Algorithm BCSO:0855 as here, would be cleaner. The definition's "energy" reading is physical and needs a model of computation that the time and memory readings do not; energy scaling of biological computation is not a complexity class in the formal sense. The quadratic-attention example (field 14) is stated as authoring judgment. The statement that MDPs are polynomial by linear programming (S7) is quoted from memory of the paper's results and graded moderate. Wanted relation: "bounds / bounded by" from a complexity profile to a decision horizon; BCSOR:025 contributes to Latency is the nearest fit.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 3. CM0: coherent specification only, not independently reviewed or tested.
