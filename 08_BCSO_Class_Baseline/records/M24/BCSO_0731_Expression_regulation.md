---
id: BCSO:0731
label: Expression regulation
module: M24
parent: BCSO:0039
constraints: A02, A04, A14
predicates: none
links:
  - BCSOR:010 BCSO:0635 | sensed by: nuclear receptors (glucocorticoid, thyroid hormone receptors) and membrane receptors detect the signals that set expression
  - BCSOR:105 BCSO:0636 | triggered by: signal transduction cascades trigger changes in transcription
  - BCSOR:013 BCSO:0032 | expression regulation acts through effectors: transcription factors and chromatin modifiers
  - BCSOR:121 BCSO:0643 | modulated by: hormones change which genes are expressed and at what level
  - BCSOR:025 BCSO:0340 | expression regulation contributes to target up-regulation (glucocorticoids increase beta-adrenergic receptor expression)
  - BCSOR:008 BCSO:0019 | where expression is homeostatic, the product level is held within a target range
---
# BCSO:0731 Expression regulation

## 1. Identity
ID BCSO:0731, label Expression regulation, module M24 Biological Organization & Function, parent BCSO:0039 Homeostatic regulation (RC-3.0 draft addition, Tier 2).
Definition: "Regulation that determines which parts of an encoded specification are expressed, when, where, and at what level in response to signals and state."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A regulatory process. Parent Homeostatic regulation BCSO:0039 fits feedback-controlled expression; it fits developmental switching poorly, which has no set point (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: transcription factor binding, chromatin remodelling, microRNA silencing, alternative splicing, feedback repression (cholesterol and the SREBP pathway), hormone-induced transcription.
- Expression process BCSO:0730: the read-out; regulation sets its rate and selection.
- Heritable expression state BCSO:0733: a stored configuration that persists; regulation is the process that sets and reads it.
- Signal transduction BCSO:0636: carries the signal; regulation acts at the specification.
- Gain modulation BCSO:0631: changes the gain of a function quickly; expression regulation changes component amounts over hours.

## 4. Necessary conditions
- A signal or state input.
- Selective control of which specification segments are expressed or at what level.
- Dependence of expression on that input. Remove the dependence and expression is constitutive.

## 5. Required attributes
- `targets` (genes), `inputs` (signals, state), `effectors` (transcription factors), `direction` and magnitude.
- `target_range` where homeostatic, `latency`, `tissue`, `time` (A02).

## 6. Connections
- is_a BCSO:0039 Homeostatic regulation.
- sensed by (BCSOR:010) BCSO:0635 Receptor: nuclear receptors are both sensor and transcription factor.
- triggered by (BCSOR:105) BCSO:0636 Signal transduction.
- acts through (BCSOR:013) BCSO:0032 Effector.
- modulated by (BCSOR:121) BCSO:0643 Hormone.
- contributes to (BCSOR:025) BCSO:0340 Target up-regulation: an exemplar link to the shock case.
- has target (BCSOR:008) BCSO:0019 Target range (A04), for the homeostatic instances.

## 7. Domain profile bindings
Gene Ontology "regulation of gene expression" (GO:0010468, to confirm against the current release) binds the molecular profile [S4, moderate].

## 8. Physiological exemplar
Prolonged catecholamine exposure in shock leads to beta-adrenergic receptor down-regulation, partly by reduced receptor expression; glucocorticoids oppose this by increasing beta-receptor gene transcription, one mechanism proposed for their vasopressor-sparing effect [S2, moderate] [S1, moderate]. The cholesterol feedback loop (low sterol activates SREBP, raising LDL receptor and HMG-CoA reductase expression) is the textbook homeostatic case and the basis of statin action [S1, high].

## 9. Failure and pathophysiology
Loss of feedback (constitutive oncogenic transcription), wrong program (metaplasia, failed differentiation), resistance by compensatory expression (receptor up-regulation after chronic antagonist use, causing rebound on withdrawal) [S1, high] [S2, high]. The reasoning error is attributing a delayed drug effect to the drug's concentration rather than to the expression changes it caused (A14).

## 10. Observables and measurement
Expression levels of targets over time after a defined input, reporter assays, chromatin profiling; clinically, the delayed effects themselves (LDL fall on statins, receptor-mediated rebound) [S1, high].

## 11. Temporal behaviour
Hours to days for transcription-mediated changes [S1, high]; beta-blocker withdrawal rebound reflects receptor up-regulation over days to weeks of therapy [S3, high] [S2, high].

## 12. Clinical reasoning use
Question: has the system changed what it builds in response to a signal or a drug, and will that persist after the drug stops? It explains tapering requirements for beta-blockers and corticosteroids and why abrupt stopping is hazardous [S3, high] [S2, high].

## 13. Intervention and pharmacological evidence
Abrupt cessation of beta-blockers can precipitate angina or myocardial infarction; labels advise tapering over one to two weeks [Evidence: guideline] [S3, high]. Statins lower LDL cholesterol partly through feedback up-regulation of LDL receptor expression [Evidence: mechanistic] [S1, high]. Hydrocortisone is suggested in septic shock with ongoing vasopressor need [Evidence: guideline] [S5, high].

## 14. Non-biological realization
Gating and routing in mixture-of-experts models, feature flags and context-dependent module activation: a controller decides which parts of the codebase or which experts run, when and how much [authoring judgment]. Mapping kind: control; TM0. The analogy holds for "selection over a fixed specification in response to context". It breaks because biological regulation is distributed (no single router), slow (hours), graded and noisy, and leaves persistent state (receptor density) that changes later responses, which a stateless router does not.

## 15. Mathematical representation
Hill-type regulation of transcription: k_tx = k_0 + k_max·u^n/(K^n + u^n) for an activator input u (or K^n/(K^n + u^n) for a repressor); negative feedback where u depends on the product p closes the loop and sets p near a target.

## 16. Parameters and ranges
- transcriptional activation form | k_tx | k_0 + k_max·u^n/(K^n + u^n) | per hour | [S1, high]
- beta-blocker taper duration advised on the label | t_taper_BB | 7 to 14 | days | [S3, high]

## 17. Computational realization
An `ExpressionRegulation` loop `{targets, inputs, effectors, transfer_function, latency, target_range}`. RT05 (semantic validator) refuses attributing an effect that appears after the agent has cleared to the agent's concentration without an expression mechanism declared (A14); RT09 (assurance kernel) flags abrupt-stop orders for agents with declared expression-mediated rebound; RT11 (monitor) watches for rebound after withdrawal. [authoring judgment]

## 18. Predicate roles
No predicate names Expression regulation in its source basis. Rebound after withdrawal is a paradoxical response that P017 ReassessmentRequired treats as reopening the differential [S6, high]. [authoring judgment]

## 19. Executable check
`validate_expression_regulation(r)` refuses an instance with no declared input or target genes, refuses a homeostatic instance with no target range (A04), and refuses an abrupt-stop plan for an agent with declared up-regulation rebound unless an exception is authorized.

## 20. Falsifier
If target product levels did not change after a declared input under conditions where the regulator is present and functional, the regulation link from that input to those targets would be wrong.

## 21. Competency questions
- Has this signal or drug changed what the system builds?
- Will that change persist after the drug stops, and is rebound expected?
- Is this regulation homeostatic (with a target) or a program switch?

## 22. Axiom bindings
- A02 State-time binding: expression changes lag inputs.
- A04 Targeted regulation: homeostatic instances reference a target range.
- A14 Causal-claim burden: delayed effects are attributed through a declared expression mechanism.

## 23. Source register
- S1: Alberts B et al., 2022, Molecular Biology of the Cell, 7th edition, W. W. Norton; control of gene expression chapter; edition and page to confirm.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenergic agonists and antagonists, and adrenocortical steroids chapters; edition and page to confirm.
- S3: US prescribing information for metoprolol tartrate (Lopressor), DailyMed, https://dailymed.nlm.nih.gov; boxed warning on abrupt cessation; section text to confirm.
- S4: Gene Ontology Consortium (Aleksander SA et al.), 2023, The Gene Ontology knowledgebase in 2023, Genetics 224(1):iyad031.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P017.

## 24. Known gaps and limitations
Parent Homeostatic regulation BCSO:0039 forces a target (A04) on every instance, but much expression regulation (developmental switching, differentiation, stress programs) has no set point; the upper-level "Regulatory process" (the parent of Counter-regulatory signalling BCSO:0311) would fit better. The BCSOR:008 link is therefore restricted in its note to homeostatic instances.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
