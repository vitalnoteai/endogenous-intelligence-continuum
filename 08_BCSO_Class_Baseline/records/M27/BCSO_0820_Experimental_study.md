---
id: BCSO:0820
label: Experimental study
module: M27
parent: BCSO:0817
constraints: A14, A15, A21, A49
predicates: none
links:
  - BCSOR:001 BCSO:0133 | has part: the interventions the investigator assigns and delivers to units under the protocol
  - BCSOR:001 BCSO:0484 | has part: random allocation, when the assignment mechanism is randomized
  - BCSOR:059 BCSO:0840 | governed by: the study protocol that fixes assignment, endpoints and analysis before results are known
  - BCSOR:053 BCSO:0444 | authorized by: the informed consent of participants, or an approved waiver
  - BCSOR:093 BCSO:0153 | uses decision rule: prespecified interim stopping rules for benefit, harm or futility
---
# BCSO:0820 Experimental study

## 1. Identity
ID BCSO:0820, label Experimental study, module M27 Knowledge Generation & Learning Systems, release parent BCSO:0817 Study (RC-3.0 draft, Tier 2).
Definition: "A study in which the investigator assigns the intervention or exposure to units according to a protocol."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A planned process (via Study): the defining part is an assignment act carried out by the investigator. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: CRASH-2 (randomized, placebo-controlled, tranexamic acid in bleeding trauma patients); Rivers et al. early goal-directed therapy trial; a cluster-randomized trial of a sepsis alert; an A/B test of two triage screen designs; a non-randomized dose-escalation phase 1 study (assignment by protocol, not chance).
- Observational study (BCSO:0832, Tier 2): exposures arise without investigator assignment. The test: who decided which unit got which exposure? If the investigator, by protocol, the study is experimental.
- Randomization (BCSO:0484, Tier 2): one assignment mechanism; experimental studies may assign by other rules (alternation, dose cohorts), which weakens causal identification but keeps the class.
- Replication attempt (BCSO:0837, Tier 2): may or may not be experimental.
- Intervention BCSO:0133 in care: delivered for the patient's benefit under a care plan; in an experimental study the same act is assigned to answer a question.
- Diagnostic test BCSO:0119: one patient, no assignment.

## 4. Necessary conditions
- A study (protocol, question, evidence generation).
- The investigator, not the unit or its clinician, determines which intervention or exposure each unit receives.
- Assignment follows the protocol. Remove investigator assignment and the study is observational.

## 5. Required attributes
- All Study attributes, plus `assignment_mechanism` (simple, block, stratified or cluster randomization; alternation; dose cohort; other), `allocation_concealment`, `arms[]` with intervention and comparator (BCSO:0480), `masking` (who is blinded), `unit_of_assignment` (patient, cluster, period), `estimand` (A49), `interim_analyses` and `stopping_rules`, `data_monitoring_committee`, `consent_model`.

## 6. Connections
- is_a BCSO:0817 Study (release parent, Tier 1).
- has part (BCSOR:001) BCSO:0133 Intervention: the assigned interventions.
- has part (BCSOR:001) BCSO:0484 Randomization: the chance mechanism, when used.
- governed by (BCSOR:059) BCSO:0840 Study protocol: assignment and analysis rules.
- authorized by (BCSOR:053) BCSO:0444 Consent: participant authorization.
- uses decision rule (BCSOR:093) BCSO:0153 Stopping rule: interim stopping.

## 7. Domain profile bindings
Not warranted: trials are identified by registry numbers and described by CONSORT items rather than by a terminology code; no clean code match for the class exists in a named domain profile.

## 8. Physiological exemplar
CRASH-2 assigned 20,211 adult trauma patients with, or at risk of, significant bleeding to tranexamic acid or matching placebo by randomization; all-cause 28-day mortality fell from 16.0 to 14.5 percent [S1, high]. Rivers et al. randomized 263 patients with severe sepsis or septic shock in one emergency department to early goal-directed therapy or standard care; in-hospital mortality was 30.5 versus 46.5 percent [S3, high]. Three later multicentre experimental studies, among them ProCESS, did not reproduce a mortality benefit [S4, high], which shows why assignment alone does not settle a claim.

## 9. Failure and pathophysiology
Experimental studies fail by broken allocation concealment (assignment predictable, selection bias returns), unmasking, differential attrition, contamination between arms, protocol deviation, a comparator no longer representing usual care (one explanation offered for the later early goal-directed therapy trials), and single-centre effect sizes that do not transport [S2, high] [S4, moderate]. [authoring judgment] on the comparator explanation.

## 10. Observables and measurement
Reported per CONSORT: allocation sequence generation, concealment, masking, participant flow, baseline balance, losses, effect estimates with confidence intervals [S2, high]. Online controlled experiments report the same in a different vocabulary (randomization unit, sample ratio mismatch, guardrail metrics) [S5, high].

## 11. Temporal behaviour
Assignment precedes outcome by design; follow-up runs to the outcome horizon (28 days in CRASH-2) [S1, high]. Interim analyses occur at prespecified information fractions. An A/B test may run for days; a mortality trial for years. [authoring judgment]

## 12. Clinical reasoning use
Question: was this effect estimated from investigator-assigned exposure, so that confounding by indication is controlled by design? The error from ignoring the class is reading an observational association as if it came from assignment (A15), or the reverse, discounting a well-run trial as "just another study". [authoring judgment]

## 13. Intervention and pharmacological evidence
Tranexamic acid reduces mortality in bleeding trauma patients [Evidence: RCT] [S1, high]. Early goal-directed therapy showed benefit in one single-centre trial [Evidence: RCT] [S3, high] that later multicentre trials did not reproduce [Evidence: RCT] [S4, high].

## 14. Non-biological realization
A controlled intervention experiment run by or on a learning system: an online A/B test, an ablation study where the experimenter removes a model component, a randomized rollout of a new policy to a fraction of traffic [S5, high]. Mapping kind: functional; TM2, since the causal logic of assignment is identical across domains. [authoring judgment]

## 15. Mathematical representation
Units i = 1..n; assignment A_i ∈ {arms} set by mechanism g (for randomization, A ⊥ (Y(a), X) for all a); potential outcomes Y_i(a); estimand θ = E[Y(1) − Y(0)] or a ratio; under randomization θ is identified by the contrast of observed arm means. Without chance assignment, identification needs assumptions as in observational studies. [authoring judgment]

## 16. Parameters and ranges
- Rivers early goal-directed therapy trial size | n_Rivers | 263 | patients | [S3, high]
- Rivers in-hospital mortality, standard care vs early goal-directed therapy | m_Rivers | 0.465 vs 0.305 | proportion | [S3, high]
- conventional two-sided type I error for a confirmatory trial | alpha_trial | 0.05 | probability | [authoring judgment]

## 17. Computational realization
An `ExperimentalStudy` record (subtype of `Study`) in RT06 (event-sourced state store) with an assignment log. RT05 (semantic validator) refuses a causal effect estimate labelled experimental when the assignment log is missing or allocation was by unit choice; RT09 (assurance kernel) checks that consent or an approved waiver exists before assignment; RT11 (monitor) evaluates stopping rules at interim looks. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0820 in its source basis; experimental studies feed predicates only through the evidence items and estimates they produce.

## 19. Executable check
`validate_experimental_study(s)` requires assignment mechanism, assignment log, arms with comparator, estimand, consent model and stopping rules. It refuses a study labelled experimental whose exposures were chosen by clinicians or units, refuses assignment before consent (unless an approved waiver is recorded), and refuses an interim efficacy claim not covered by a prespecified stopping rule.

## 20. Falsifier
If effect estimates from investigator-assigned studies agreed with those from well-adjusted observational studies of the same questions no more often than chance, or showed no less confounding, the distinction this class draws would not carry epistemic weight.

## 21. Competency questions
- Did the investigator assign the exposure, and by what mechanism?
- Was allocation concealed and were assessors masked?
- Which stopping rules applied, and did any trigger?

## 22. Axiom bindings
- A14 Causal-claim burden: the assignment mechanism is the design basis of the causal claim.
- A15 Association non-equivalence: the class separates assigned-exposure evidence from association.
- A21 Adverse response monitoring: benefit and harm are monitored concurrently during the study.
- A49 Estimand declaration: the effect estimated is declared before analysis.

## 23. Source register
- S1: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S2: Schulz KF, Altman DG and Moher D, 2010, CONSORT 2010 statement: updated guidelines for reporting parallel group randomised trials, BMJ 340:c332.
- S3: Rivers E et al., 2001, Early goal-directed therapy in the treatment of severe sepsis and septic shock, New England Journal of Medicine 345(19):1368 to 1377.
- S4: ProCESS Investigators, 2014, A randomized trial of protocol-based care for early septic shock, New England Journal of Medicine 370(18):1683 to 1693.
- S5: Kohavi R, Tang D and Xu Y, 2020, Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing, Cambridge University Press; chapter and page to confirm.

## 24. Known gaps and limitations
Release finding: there is no relation for "realizes plan"; the link to the protocol uses BCSOR:059 governed by, which is defined for policy or requirement targets. Field 8 mentions three multicentre trials but cites only ProCESS; ARISE and ProMISe are not in the register. No relation separates "assigned" from "observed" exposure at the link level; the distinction lives in the assignment attribute. Masking (BCSO:0847) and Adaptive design (BCSO:0844) are Tier 3 (wanted links: BCSOR:001 has part BCSO:0847; is_a child BCSO:0844 of Study design, Tier 3).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
