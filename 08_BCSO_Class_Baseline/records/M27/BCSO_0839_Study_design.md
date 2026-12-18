---
id: BCSO:0839
label: Study design
module: M27
parent: Information content entity
constraints: A14, A15, A48, A49
predicates: none
links:
  - BCSOR:103 BCSO:0817 | is about: the study whose selection, allocation, comparison, follow-up and analysis it specifies
  - BCSOR:101 BCSO:0838 | derived from: the design is chosen to answer a research question
  - BCSOR:118 BCSO:0484 | has member: the allocation mechanism, randomization in an experimental design
  - BCSOR:118 BCSO:0480 | has member: the comparator arm or comparison group
  - BCSOR:066 BCSO:0263 | has boundary condition: the identification assumptions the design leaves to be argued rather than secured by construction
  - BCSOR:001 BCSO:0840 | part of: the design is a section of the study protocol
---
# BCSO:0839 Study design

## 1. Identity
ID BCSO:0839, label Study design, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity specifying how units are selected, allocated, compared, followed and analysed in a study."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a specification, realized by a study's conduct. It is the design of a particular study, though design types (parallel RCT, cohort) are often named generically; the record treats the type as an attribute. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the CRASH-2 design (individually randomized, placebo-controlled, double-blind, parallel group, 28-day follow-up, intention-to-treat analysis); a retrospective cohort design with propensity-score weighting; a test-negative case-control design; a cluster-randomized stepped-wedge rollout of a sepsis alert; an A/B test design.
- Study protocol BCSO:0840: the whole plan, including objectives, eligibility, interventions, endpoints, analysis plan and conduct rules; the design is the part that fixes selection, allocation, comparison, follow-up and analysis structure.
- Study BCSO:0817: the process that realizes the design.
- Research question BCSO:0838: what is asked; the design is how it will be answered.
- Testing strategy BCSO:0395: a plan for testing one patient; not an inquiry design.
- Adaptive design BCSO:0844 (Tier 3): a subkind permitting prespecified modifications.

## 4. Necessary conditions
- A rule for selecting units (eligibility, sampling).
- A rule for exposure: allocation (experimental) or ascertainment (observational).
- A comparison structure, a follow-up scheme and an analysis approach.
Remove the comparison and follow-up structure and what remains is a data collection plan.

## 5. Required attributes
- `design_type` (parallel RCT, cluster RCT, crossover, cohort, case-control, cross-sectional, diagnostic accuracy, before-after, interrupted time series), `unit` (patient, cluster, site), `selection`, `allocation` (randomized with method, or observed), `masking`, `comparator`, `follow_up` (time zero, duration, outcome horizon), `analysis_population` (intention-to-treat, per-protocol), `estimand_ref`, `controls_for[]` (biases addressed by design), `identification_assumptions[]`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0817 Study.
- derived from (BCSOR:101) BCSO:0838 Research question.
- has member (BCSOR:118) BCSO:0484 Randomization.
- has member (BCSOR:118) BCSO:0480 Comparator.
- has boundary condition (BCSOR:066) BCSO:0263 Identification assumption.
- part of (BCSOR:001) BCSO:0840 Study protocol.

## 7. Domain profile bindings
Not warranted: design types are named in methodological taxonomies and reporting checklists, not by a terminology code that matches this class cleanly.

## 8. Physiological exemplar
CRASH-2 randomized 20,211 adult trauma patients with, or at risk of, significant bleeding to tranexamic acid or matching placebo, with masking of patients and staff, and analysed all-cause death in hospital within 4 weeks by intention to treat [S1, high]. Randomization and masking secured exchangeability by design; the observational PROMMTT cohort of transfusion ratios had to argue it by adjustment, and remained exposed to survival bias [S2, high].

## 9. Failure and pathophysiology
Design failures: no concurrent comparator (before-after designs confounded by secular trends), inadequate allocation concealment, unmasked subjective outcomes, misaligned time zero (immortal-time bias), selection on a collider, inadequate follow-up, and analysis populations that break randomization [S3, high] [S4, high]. A design that cannot identify the estimand cannot be rescued by analysis. [authoring judgment]

## 10. Observables and measurement
Design features are reported per CONSORT for trials [S5, high] and STROBE for observational studies [S6, high]; risk of bias from design is appraised with domain-based tools (for example RoB 2 for randomized trials, ROBINS-I for non-randomized studies). [authoring judgment]

## 11. Temporal behaviour
Fixed before enrolment and recorded in the protocol; changes after data are seen convert a confirmatory study to an exploratory one, except prespecified adaptations. [authoring judgment]

## 12. Clinical reasoning use
Question: which biases did this design control by construction, and which must I still worry about? The error from ignoring the class is trusting a result without asking how units were allocated and compared, as when observational transfusion-ratio associations were read as effects [S2, high] [S4, high].

## 13. Intervention and pharmacological evidence
Not warranted: a design specifies how evidence about interventions is produced and is not itself acted on by drugs; evidence-type tags on intervention claims are derived from the design of the producing study.

## 14. Non-biological realization
Experimental design of an A/B test, ablation or benchmark: unit of randomization (user, session, seed), allocation ratio, comparator configuration, evaluation horizon and analysis plan. Mapping kind: identity/reuse for controlled experiments in software, since the statistical design concepts are the same; TM1. [authoring judgment]

## 15. Mathematical representation
Design D = ⟨selection S(u), allocation mechanism π(a | u) (known if randomized, unknown if observational), comparator c, masking M, time zero t_0, follow-up horizon h, analysis g⟩. Exchangeability Y^a ⊥ A holds by construction when π is randomized independent of potential outcomes; otherwise only conditionally, Y^a ⊥ A | X, as an assumption [S4, high]. [authoring judgment]

## 16. Parameters and ranges
- CRASH-2 randomized participants | n_CRASH2 | 20,211 | patients | [S1, high]
- CRASH-2 allocation ratio | r_alloc_CRASH2 | 1:1 | ratio | [S1, high]

## 17. Computational realization
A `StudyDesign` structure inside a protocol, with typed fields for allocation, masking, comparator, time zero and analysis population. RT05 (semantic validator) derives the evidence-type tag (RCT, observational) from it and refuses causal labels for designs whose identification assumptions are undeclared; RT07 (reasoning engine) uses it to rank evidence. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0839 in its source basis; the design reaches predicates through the evidence quality that P006 evaluates.

## 19. Executable check
`validate_design(d)` requires selection, allocation, comparator, time zero, follow-up and analysis population. It refuses a design labelled randomized without an allocation method, refuses a comparative design with no comparator, refuses a time zero after the start of exposure-defined follow-up, and flags subjective outcomes with no masking of assessors.

## 20. Falsifier
If results of studies with randomized allocation and masking were found no less biased, on average, than those of unmasked or non-randomized designs addressing the same questions, the design features this record treats as bias controls would not be doing that work.

## 21. Competency questions
- How were units selected, allocated and compared in this study?
- Which biases does the design control by construction?
- Can this design identify the declared estimand?

## 22. Axiom bindings
- A14 Causal-claim burden: the design determines which causal claims the study can support.
- A15 Association non-equivalence: non-randomized designs yield associations unless assumptions hold.
- A48 Causal role contextuality: the design fixes which variables act as exposure, outcome and confounders.
- A49 Estimand declaration: the design must be able to identify the declared estimand.

## 23. Source register
- S1: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S2: Holcomb JB et al., 2013, The prospective, observational, multicenter, major trauma transfusion (PROMMTT) study: comparative effectiveness of a time-varying treatment with competing risks, JAMA Surgery 148(2):127 to 136.
- S3: Rothman KJ, Greenland S, Lash TL, 2008, Modern Epidemiology, 3rd edition, Lippincott Williams and Wilkins; chapters on study design; edition and page to confirm.
- S4: Hernán MA, Robins JM, 2016, Using big data to emulate a target trial when a randomized trial is not available, American Journal of Epidemiology 183(8):758 to 764.
- S5: Schulz KF, Altman DG, Moher D, 2010, CONSORT 2010 statement: updated guidelines for reporting parallel group randomised trials, BMJ 340:c332.
- S6: von Elm E et al., 2007, The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies, Lancet 370(9596):1453 to 1457.

## 24. Known gaps and limitations
Release finding: definition and parent fit, but the class mixes design types (a reusable pattern) with the design of one study; the record treats type as an attribute. Masking BCSO:0847 (Tier 3) is a design element (wanted link: BCSOR:118 has member BCSO:0847, Tier 3); Adaptive design BCSO:0844 and Single-unit trial design BCSO:0850 are Tier 3 subkinds. BCSOR:066 has boundary condition is the nearest relation from a design to the identification assumptions it leaves open.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
