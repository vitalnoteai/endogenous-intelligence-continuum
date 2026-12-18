---
id: BCSO:0847
label: Masking
module: M27
parent: Process
constraints: A13, A26, A41, A44
predicates: none
links:
  - BCSOR:118 BCSO:0839 | member of: masking of participants, care providers, outcome assessors and analysts is an element of the study design
  - BCSOR:059 BCSO:0840 | governed by: who is masked, how, and the conditions for emergency unmasking are prespecified in the protocol
  - BCSOR:044 BCSO:0484 | follows: masking begins at allocation and protects the comparison that randomization creates
  - BCSOR:111 BCSO:0108 | inhibits: masking impedes performance and detection bias arising from knowledge of allocation
  - BCSOR:060 BCSO:0182 | recorded in: every unmasking event, who, when and why, is logged
---
# BCSO:0847 Masking

## 1. Identity
ID BCSO:0847, label Masking, module M27 Knowledge Generation & Learning Systems, release parent Process (RC-3.0 draft, Tier 3).
Definition: "A process withholding allocation or outcome-relevant information from participants, operators or assessors to prevent biased behaviour or assessment."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process that runs for the duration of a study (or an evaluation), maintained by procedures such as matching placebo and separated roles. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
Instances: matching placebo ampoules in a drug trial; blinded outcome adjudication committees; analysts working on recoded arm labels; graders scoring model outputs without knowing which model produced them [S1, high].
- Allocation concealment: hides the upcoming assignment before enrolment, preventing selection bias; masking hides the assignment after allocation, preventing performance and detection bias. Concealment is always possible; masking is not [S1, high].
- Randomization BCSO:0484: creates comparable groups; masking keeps them comparable in care and assessment.
- Pharmacological masking of a clinical sign (beta-blockade masking the heart-rate rise of baroreflex compensation, which hides shock index and tachycardia) is a homonym: an agent concealing a sign, not an inquiry process. It belongs with BCSO:0189 Sign and confounding of indicators, not here. [authoring judgment]
- Study design BCSO:0839: specifies masking; this class is the process carried out.

## 4. Necessary conditions
- Information about allocation, or outcome-relevant information, that could change behaviour or assessment.
- A named party from whom it is withheld (participant, care provider, outcome assessor, analyst). Terms such as "double blind" are ambiguous and must be replaced by naming the parties [S2, high].
- A procedure that withholds it. Remove the procedure and the label "blinded" has no content.

## 5. Required attributes
- `masked_parties[]` (participant, provider, assessor, analyst, committee), `method` (matching placebo, double dummy, sham procedure, central adjudication, label recoding), `start` and `end`, `unmasking_conditions`, `unmasking_log_ref`, `masking_assessment` (guess tests, if done), `outcome_subjectivity` of the endpoints protected.

## 6. Connections
- is_a Process (release parent, upper level).
- member of (BCSOR:118) BCSO:0839 Study design.
- governed by (BCSOR:059) BCSO:0840 Study protocol.
- follows (BCSOR:044) BCSO:0484 Randomization.
- inhibits (BCSOR:111) BCSO:0108 Bias: performance and detection bias.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.

## 7. Domain profile bindings
Not warranted: masking is reported under CONSORT by naming who was masked; there is no terminology code that cleanly identifies the process.

## 8. Physiological exemplar
CRASH-2 randomized 20,211 bleeding trauma patients to tranexamic acid or matching placebo, with patients and trial staff masked; all-cause hospital death within 4 weeks was 14.5 percent versus 16.0 percent [S3, high]. In septic shock, VASST compared vasopressin with noradrenaline as masked infusions, so titration of open-label vasopressors could not follow knowledge of the study drug [S4, moderate]. Trials of MAP targets cannot easily mask the target from clinicians, so masking of outcome assessors and a hard outcome (mortality) carry the protection instead. [authoring judgment]

## 9. Failure and pathophysiology
Masking fails when the intervention has recognisable effects (a pressor's heart-rate or skin effects, a drug's taste), when allocation is deduced from laboratory values, when unmasking is not logged, and when outcomes are subjective and assessors unmasked. Trials not reported as double-blind gave odds ratios about 17 percent more favourable [S5, high]; non-blinded outcome assessors exaggerated odds ratios by about 36 percent on average [S6, high].

## 10. Observables and measurement
Who was masked, the method, unmasking events and their reasons; optionally a guess test at the end (participants and assessors guess allocation), though its interpretation is debated [S1, high]. Reported under CONSORT item on blinding [S7, high].

## 11. Temporal behaviour
Begins at allocation and lasts until database lock, or until outcome assessment for assessor masking; emergency unmasking is an event that ends masking for one unit. [authoring judgment]

## 12. Clinical reasoning use
Question: could knowledge of allocation have changed care or assessment in this study? The error from ignoring it is accepting an unmasked trial's subjective-outcome benefit at face value [S6, high].

## 13. Intervention and pharmacological evidence
Meta-epidemiological studies show larger apparent treatment effects in trials without masking, especially for subjective outcomes [Evidence: observational] [S5, high] [S6, high]. Reporting standards require naming who was masked and how [Evidence: expert consensus] [S7, high].

## 14. Non-biological realization
Blind evaluation of AI systems: graders see outputs without model identity; test labels are isolated from developers; held-out test sets are kept from the training pipeline. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For party p and information I (allocation A or outcome-relevant data), masking holds over interval [t_0, t_1] if p's information set F_p(t) excludes I for t in that interval; detection bias arises when assessment Y* = Y + δ(A) with δ ≠ 0 under knowledge of A; masking forces δ independent of A. [authoring judgment]

## 16. Parameters and ranges
- exaggeration of odds ratios in trials not double-blind | ROR_notblind | about 0.83 | ratio of odds ratios | [S5, high]
- exaggeration of odds ratios with non-blinded assessors, binary outcomes | ROR_assessor | about 0.64 | ratio of odds ratios | [S6, high]
- CRASH-2 all-cause death, tranexamic acid versus placebo | m28_CRASH2 | 0.145 vs 0.160 | proportion | [S3, high]

## 17. Computational realization
A `MaskingState` per party and study, with an access-control list over allocation and outcome fields. RT09 (assurance kernel) enforces it as a permission gate on reads of masked fields; RT06 (event-sourced state store) logs each unmasking with actor, time and reason; RT05 (semantic validator) refuses a study design that says "double blind" without naming parties. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Masking in its source basis; unmasking events are audited through the general provenance predicates, not as a masking-specific argument.

## 19. Executable check
`validate_masking(m)` requires named masked parties, a method and an unmasking log. It refuses "double blind" without parties named, refuses an assessor read of allocation fields during the masked interval without a logged unmasking, and refuses an unmasking event with no reason.

## 20. Falsifier
If trials with unmasked assessors and subjective outcomes reported treatment effects no larger than otherwise similar masked trials across meta-epidemiological studies, masking would not be preventing detection bias.

## 21. Competency questions
- Who in this study knew the allocation, and when?
- Were outcome assessors masked for subjective endpoints?
- Which unmasking events occurred, and why?

## 22. Axiom bindings
- A13 Provenance requirement: the masking status of each assessment is part of its provenance.
- A26 Audit reconstructability: who knew what and when can be reconstructed.
- A41 Observation act/result separation: masking acts on the observer, not the result; the assessment act carries its masking status.
- A44 Procedure dependence: masked and unmasked assessment are different procedures with different expected results.

## 23. Source register
- S1: Schulz KF, Grimes DA, 2002, Blinding in randomised trials: hiding who got what, Lancet 359(9307):696 to 700.
- S2: Devereaux PJ, Manns BJ, Ghali WA et al., 2001, Physician interpretations and textbook definitions of blinding terminology in randomized controlled trials, JAMA 285(15):2000 to 2003.
- S3: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S4: Russell JA, Walley KR, Singer J et al., 2008, Vasopressin versus norepinephrine infusion in patients with septic shock (VASST), New England Journal of Medicine 358(9):877 to 887.
- S5: Schulz KF, Chalmers I, Hayes RJ, Altman DG, 1995, Empirical evidence of bias: dimensions of methodological quality associated with estimates of treatment effects in controlled trials, JAMA 273(5):408 to 412.
- S6: Hróbjartsson A, Thomsen AS, Emanuelsson F et al., 2012, Observer bias in randomised clinical trials with binary outcomes: systematic review of trials with both blinded and non-blinded outcome assessors, BMJ 344:e1119.
- S7: Schulz KF, Altman DG, Moher D, 2010, CONSORT 2010 statement: updated guidelines for reporting parallel group randomised trials, BMJ 340:c332.

## 24. Known gaps and limitations
Release finding: the label "Masking" collides with clinical usage (beta-blockade masks tachycardia; the RC-3.0 pressor exemplar uses that sense). The record excludes the homonym in field 3; a separate class for sign concealment by an agent may be needed. Allocation concealment has no class. BCSOR:111 inhibits BCSO:0108 Bias strains the range (defined for processes, functions, capacities or recovery; Bias is a quality); a relation "protects against / mitigates" from a procedure to a bias would be cleaner (BCSOR:099 mitigated by runs from hazard to mitigation, the wrong direction for this record). Study design BCSO:0839 asked for has member BCSO:0847; the inverse member of is written here. Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
