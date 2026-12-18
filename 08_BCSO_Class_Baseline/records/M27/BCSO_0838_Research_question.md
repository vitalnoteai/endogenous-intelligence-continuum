---
id: BCSO:0838
label: Research question
module: M27
parent: Information content entity
constraints: A31, A40, A49
predicates: none
links:
  - BCSOR:103 BCSO:0485 | is about: the population (P) to which the answer should apply
  - BCSOR:103 BCSO:0133 | is about: the intervention or exposure (I or E) whose effect, accuracy or association is asked about
  - BCSOR:118 BCSO:0480 | has member: the comparator (C) against which the intervention or exposure is contrasted
  - BCSOR:118 BCSO:0024 | has member: the outcome specification (O), with its measure and horizon
  - BCSOR:101 BCSO:0482 | derivation of: the estimand is derived from the question once intercurrent events and summary measure are fixed
  - BCSOR:112 BCSO:0817 | tested by: a study is designed and conducted to answer it
  - BCSOR:101 BCSO:0843 | derived from: questions are motivated by an unmet need or a declared evidence gap
---
# BCSO:0838 Research question

## 1. Identity
ID BCSO:0838, label Research question, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity specifying population, exposure or intervention, comparator, outcome and context (PICO) that an inquiry is designed to answer."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity of interrogative form: it specifies what an inquiry must answer, and is satisfied by an answer, not by being true. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: "In adult trauma patients with, or at risk of, significant haemorrhage, does tranexamic acid compared with placebo reduce death in hospital within 4 weeks?" (the CRASH-2 question); "In adults with septic shock, does a MAP target of 65 mmHg compared with a higher target reduce 90-day mortality?"; a guideline panel's PICO question for a systematic review; a formal task specification posed to a research agent.
- Diagnostic question BCSO:0118: asks about one patient's condition; a research question asks a general question about a population.
- Hypothesis BCSO:0113: asserts a proposition that may be true or false; a question asks, and may be answered without a prior hypothesis (estimation questions).
- Testable prediction BCSO:0842: a consequence derived from a hypothesis; a question may produce predictions but is not one.
- Estimand BCSO:0482 (Tier 2): the precise target quantity derived from the question, with intercurrent-event strategy and summary measure.
- Unmet need BCSO:0843: the gap that motivates a question; a question specifies what to find out about it.

## 4. Necessary conditions
- A population (remove it and the answer has no scope).
- An intervention, exposure, test or prognostic factor of interest.
- An outcome; for comparative questions a comparator.
- Context (setting, time frame) sufficient to say which evidence answers it.

## 5. Required attributes
- `id`, `text`, `population`, `intervention_or_exposure`, `comparator` (or none, for descriptive or prognostic questions), `outcomes[]` with measures and horizon, `context` (setting, time), `question_type` (therapy, harm, diagnosis, prognosis, aetiology, description), `estimand_ref`, `source_need`, `owner` and `date`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0485 Target population.
- is about (BCSOR:103) BCSO:0133 Intervention.
- has member (BCSOR:118) BCSO:0480 Comparator.
- has member (BCSOR:118) BCSO:0024 Outcome specification.
- derivation of (BCSOR:101) BCSO:0482 Estimand.
- tested by (BCSOR:112) BCSO:0817 Study.
- derived from (BCSOR:101) BCSO:0843 Unmet need.

## 7. Domain profile bindings
Not warranted: research questions are written in natural language with PICO elements, and no terminology code identifies a question as a class; the elements themselves may carry codes.

## 8. Physiological exemplar
CRASH-2 asked whether early administration of tranexamic acid, compared with placebo, reduced death in hospital within 4 weeks in adult trauma patients with, or at risk of, significant bleeding within 8 hours of injury [S3, high]. Each PICO element constrained the design: population (bleeding trauma adults within 8 h), intervention (1 g loading then 1 g over 8 h), comparator (placebo), outcome (all-cause death in hospital within 4 weeks). [S3, high]

## 9. Failure and pathophysiology
Questions fail by vagueness (no population or outcome, so any result can be claimed as an answer), by choosing surrogate outcomes that do not matter to patients, by comparators that make the intervention look good (placebo where an active standard exists), by being already answered (research waste), and by drifting during the study so that the question answered differs from the one asked [S1, high] [S2, high]. [authoring judgment]

## 10. Observables and measurement
Completeness of the PICO elements; presence in protocol and registration; agreement between the registered question and the reported one [S2, high]. Whether existing systematic reviews already answer the question. [authoring judgment]

## 11. Temporal behaviour
Fixed at protocol registration; may be refined before data are seen, but changes after unblinding make the result exploratory. Questions persist across studies and are re-asked in reviews and guideline updates. [authoring judgment]

## 12. Clinical reasoning use
Question: does this evidence answer the question I have, for my patient? The error from ignoring the class is applying evidence whose population, comparator or outcome differs from the clinical question, the root of many indirectness judgments in evidence appraisal [S1, high] [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: a research question specifies an inquiry and is not acted on by drugs or interventions; the interventions it asks about are handled in the studies and recommendations that answer it.

## 14. Non-biological realization
A formal query or task specification posed to an autonomous research agent: system or population of interest, manipulation, baseline, metric and conditions, from which the agent designs and runs an evaluation. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
RQ = ⟨P, I, C, O = {(outcome, measure, horizon)}, context, type⟩. An answer is a function from evidence to an estimate of a contrast g(E[Y^I], E[Y^C]) in P over horizon h (comparative questions), or of a parameter of P (descriptive questions); the estimand is RQ completed with intercurrent-event strategies and summary measure [S4, high]. [authoring judgment]

## 16. Parameters and ranges
- CRASH-2 eligibility window from injury | t_elig_CRASH2 | within 8 | h | [S3, high]
- CRASH-2 primary outcome horizon | h_CRASH2 | 4 | weeks | [S3, high]

## 17. Computational realization
A `ResearchQuestion` record with structured PICO fields, stored in RT06 (event-sourced state store) and referenced by studies, reviews and guideline recommendations. RT03 (ontology and profile resolver) codes P, I, C and O against domain vocabularies, enabling question-driven retrieval of evidence; RT05 (semantic validator) refuses a study or review with no linked question. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0838 in its source basis; questions enter predicates only through the scope of the evidence that answers them, which P006 checks.

## 19. Executable check
`validate_research_question(q)` requires population, intervention or exposure, outcome with horizon, and question type; for comparative types it requires a comparator. It refuses a question with no population, refuses a comparative question without comparator, and flags a study whose reported question differs from its registered one.

## 20. Falsifier
If studies and reviews built on fully specified PICO questions were no less prone to indirectness, outcome switching or research waste than those built on loosely stated aims, the structure required by this class would not be doing its job.

## 21. Competency questions
- What exactly was this study or review designed to answer?
- Does the evidence match my question in population, comparator and outcome?
- Which estimand follows from this question?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the population and context bound the answer.
- A40 Falsifiability: a well-posed question can be answered in a way that contradicts expectations.
- A49 Estimand declaration: comparative questions lead to declared estimands.

## 23. Source register
- S1: Richardson WS, Wilson MC, Nishikawa J, Hayward RS, 1995, The well-built clinical question: a key to evidence-based decisions, ACP Journal Club 123(3):A12 to A13.
- S2: Higgins JPT, Thomas J et al. (editors), 2023, Cochrane Handbook for Systematic Reviews of Interventions, version 6.4, Cochrane; chapter on defining the review question; chapter number to confirm.
- S3: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S4: International Council for Harmonisation, 2019, ICH E9(R1) Addendum on estimands and sensitivity analysis in clinical trials to the guideline on statistical principles for clinical trials, step 4.

## 24. Known gaps and limitations
Release finding: the definition is PICO-specific; descriptive, prognostic and mechanistic questions lack a comparator, and the record makes the comparator conditional on question type. BCSOR:118 has member is used for the C and O elements because no "has element" relation for structured information content exists; BCSOR:001 has part would also do. The relation from question to the study that answers it uses BCSOR:112 tested by, whose range includes "question".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
