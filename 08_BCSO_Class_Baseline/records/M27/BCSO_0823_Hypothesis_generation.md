---
id: BCSO:0823
label: Hypothesis generation
module: M27
parent: Process
constraints: A10, A11, A15, A28
predicates: none
links:
  - BCSOR:101 BCSO:0113 | derivation of: the process is the input from which candidate hypotheses are derived
  - BCSOR:101 BCSO:0115 | derivation of: it populates the differential set of competing hypotheses
  - BCSOR:020 BCSO:0360 | responds to: an anomalous finding, inconsistent with accepted claims, is a typical trigger
  - BCSOR:044 BCSO:0821 | precedes: generated hypotheses are then exposed to falsification tests
  - BCSOR:064 BCSO:0389 | maps to: in diagnosis, generation is the first step of a diagnostic reasoning mode (pattern recognition or hypothetico-deductive)
---
# BCSO:0823 Hypothesis generation

## 1. Identity
ID BCSO:0823, label Hypothesis generation, module M27 Knowledge Generation & Learning Systems, release parent Process (RC-3.0 draft, Tier 2).
Definition: "A process that produces candidate hypotheses from observations, anomalies, prior knowledge or analogy, typically by abductive inference."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process whose outputs are information content entities (hypotheses). It can be carried out by a person, a team or a machine. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: an emergency physician, seeing a hypotensive trauma patient with a heart rate of 78 who takes metoprolol, generating "haemorrhagic shock masked by beta-blockade", "neurogenic shock" and "cardiac contusion"; Swanson's literature-based proposal that dietary fish oil might help Raynaud's syndrome; an algorithm proposing candidate drug-target pairs from a knowledge graph.
- Falsification test BCSO:0821: evaluates hypotheses; generation proposes them. The test: does the process output new candidates, or verdicts on existing ones?
- Diagnostic revision BCSO:0132: updates beliefs over a differential, which may add hypotheses; generation is the adding step.
- Diagnostic reasoning mode (BCSO:0389, Tier 2): a type of diagnostic inference covering both generation and evaluation.
- Analogy BCSO:0216: one source of candidates (A28 keeps it heuristic).
- Invention (BCSO:0825, Tier 2): a proposed solution, not a proposed explanation; generation of designs is close, and the release translation note groups them.

## 4. Necessary conditions
- Inputs: observations, anomalies, prior knowledge or analogies.
- Output: at least one candidate hypothesis not previously held in the differential for this question.
- The candidates are explanatory or predictive propositions that can be tested. A process that only ranks existing hypotheses is not generation.

## 5. Required attributes
- `generation_id`, `question_ref`, `trigger` (anomaly, new observation, unmet need, scheduled search), `inputs[]`, `method` (clinical abduction, analogy, literature-based discovery, generative search), `generator` (agent or algorithm, with version), `candidates[]`, `performed_at` (A02), `provenance`.

## 6. Connections
- is_a Process (release parent, upper level).
- derivation of (BCSOR:101) BCSO:0113 Hypothesis: candidates derived from the process.
- derivation of (BCSOR:101) BCSO:0115 Differential set: the set it populates.
- responds to (BCSOR:020) BCSO:0360 Anomalous finding: a typical trigger.
- precedes (BCSOR:044) BCSO:0821 Falsification test.
- maps to (BCSOR:064) BCSO:0389 Diagnostic reasoning mode: the diagnostic instance.

## 7. Domain profile bindings
Not warranted: hypothesis generation is a reasoning process with no code in clinical or informatics terminologies that matches it in a named domain profile.

## 8. Physiological exemplar
A trauma patient is hypotensive with a heart rate of 78. The expected compensatory tachycardia is absent: an anomaly. The clinician generates candidate explanations: haemorrhage with tachycardia blunted by the patient's chronic beta-blocker, neurogenic shock, or cardiac dysfunction. Beta-blockers can mask the tachycardic response to blood loss [S4, high]. Physicians generate a small number of diagnostic hypotheses early in an encounter and then test them [S2, high]. Outside the bedside, Swanson connected two literatures that did not cite each other (fish oil lowers blood viscosity and platelet reactivity; Raynaud's syndrome involves both) to generate the hypothesis that fish oil might help Raynaud's [S1, high].

## 9. Failure and pathophysiology
Generation fails by premature closure (too few candidates, the right one never proposed), by anchoring on the first candidate, by generating untestable candidates, and by promoting an analogy to a causal claim without test (A28). Missing the beta-blocker explanation leads to under-resuscitation of a bleeding patient read as "not tachycardic, so not in shock" [S4, moderate]. [authoring judgment] on the taxonomy.

## 10. Observables and measurement
Number of candidates generated, whether the eventually confirmed explanation was among them (a recall measure), and time to generation. In literature-based discovery, candidate novelty and later corroboration rate [S1, moderate]. [authoring judgment] on recall as a metric.

## 11. Temporal behaviour
Early and fast in diagnosis: hypotheses appear within the first minutes [S2, moderate]. Re-entered whenever an anomaly appears or tests refute the current differential. In research, generation may span years of reading or minutes of machine search. [authoring judgment]

## 12. Clinical reasoning use
Question: what else could explain this, especially what would explain the anomaly? The error from ignoring the class is a closed differential that cannot contain the true explanation, so no amount of testing finds it. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: generating hypotheses is a reasoning step with no intervention or drug acting on it; interventions follow only once hypotheses are tested.

## 14. Non-biological realization
Generative or abductive search proposing candidate explanations or designs: an anomaly-explanation module in a monitoring agent, a model that proposes candidate causes for a failing service, a literature-mining system proposing undiscovered links [S1, moderate]; abductive inference in AI systems [S3, high]. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Given observations O, background knowledge K and current differential D, generation g(O, K, D) → H_new ⊆ hypothesis space such that for each h ∈ H_new: K ∧ h ⊨ O (or makes O probable) and h ∉ D. Abduction selects h by explanatory criteria (coverage, simplicity, prior plausibility). D' = D ∪ H_new. [authoring judgment]

## 16. Parameters and ranges
Not warranted: the number of candidates and generation speed depend on the generator and question, and no sourced class-level value exists to state.

## 17. Computational realization
A `HypothesisGeneration` event in RT06 (event-sourced state store) recording inputs, method, generator version and candidates. RT07 (reasoning engine) runs abductive generation and adds candidates to the differential; RT05 (semantic validator) refuses candidates with no testable prediction and analogical candidates labelled above heuristic (A28); RT11 (monitor) raises anomalies that trigger generation. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0823 in its source basis; generated hypotheses enter P017 and P018 only once they are in the maintained differential.

## 19. Executable check
`validate_generation(g)` requires trigger, inputs, method, generator and at least one candidate. It refuses a candidate with no stated testable consequence, refuses an analogical candidate with a mapping level above heuristic, and refuses a generation event whose candidates are all already in the differential (nothing generated).

## 20. Falsifier
If diagnostic or research systems that explicitly generated alternatives in response to anomalies included the eventually confirmed explanation no more often than systems that did not, the class would not be doing the work claimed.

## 21. Competency questions
- Which hypotheses were generated for this question, by what method and from which inputs?
- Which anomaly triggered the generation?
- Was the confirmed explanation ever in the generated set?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: generated hypotheses are kept separate from the observations that prompted them.
- A11 Differential preservation: generated candidates stay representable until excluded.
- A15 Association non-equivalence: a co-occurrence that prompts a hypothesis is not evidence of causation.
- A28 Typed mapping: analogy-derived candidates stay heuristic until tested.

## 23. Source register
- S1: Swanson DR, 1986, Fish oil, Raynaud's syndrome, and undiscovered public knowledge, Perspectives in Biology and Medicine 30(1):7 to 18.
- S2: Elstein AS, Shulman LS and Sprafka SA, 1978, Medical Problem Solving: An Analysis of Clinical Reasoning, Harvard University Press; chapter and page to confirm.
- S3: Josephson JR and Josephson SG (eds), 1994, Abductive Inference: Computation, Philosophy, Technology, Cambridge University Press; chapter and page to confirm.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition; shock chapter; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the link to Hypothesis BCSO:0113 and Differential set BCSO:0115 uses BCSOR:101 derivation of, whose domain is an information artifact or observation act; generation is a process, so the use is a slight stretch (wanted relation: "produces" from a process to an information artifact). The mapping to BCSO:0389 uses BCSOR:064, a translation relation, because no "kind of at another level" relation exists. Unmet need (BCSO:0843) is a trigger of design-oriented generation but is linked from Invention, not here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
