---
id: BCSO:0350
label: Intervention cascade
module: M06
parent: BCSO:0091
constraints: A05, A15, A21, A51
predicates: none
links:
  - BCSOR:105 BCSO:0149 | triggered by: an adverse effect misread as a new condition starts a prescribing cascade
  - BCSOR:105 BCSO:0362 | triggered by: an incidental finding on a test starts a diagnostic cascade of further tests and procedures
  - BCSOR:026 BCSO:0133 | the cascade is mediated by successive interventions, each a response to the previous one
  - BCSOR:025 BCSO:0270 | each step adds harm, and cumulative harm can exceed the benefit of the first intervention
  - BCSOR:025 BCSO:0498 | the cascade contributes to treatment burden through added drugs, visits and tests
  - BCSOR:111 BCSO:0795 | inhibited by: quaternary prevention, by recognizing the adverse effect and not treating it as a new condition
---
# BCSO:0350 Intervention cascade

## 1. Identity
ID BCSO:0350, label Intervention cascade, module M06 Dysfunction & Pathology, release parent BCSO:0091 Cascade, tier 2.
Release definition (RC-3.0 draft): "Sequence in which an intervention or its findings trigger further interventions whose cumulative harms can exceed benefit."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process: a chain of interventions in which each is triggered by the previous one or its findings. Parent Cascade BCSO:0091 fits, with interventions as the propagating units. [authoring judgment]

## 3. Scope and distinctions
An instance names the index intervention, each subsequent intervention, what triggered it (an adverse effect, a finding) and the cumulative benefit-harm balance. A calcium-channel-blocker causing ankle oedema treated with a diuretic, which then causes hypokalaemia treated with potassium, is one.
- Cascade BCSO:0091: any propagating failure. Test: here the propagating units are interventions chosen by agents.
- Adverse effect BCSO:0149 and Complication BCSO:0170: single harmful outcomes. Test: a cascade needs at least two triggered interventions.
- Intervention sequence BCSO:0143: a planned order of interventions. Test: a cascade is unplanned and reactive.
- Overdiagnosis BCSO:0392: a labelling outcome that often starts a diagnostic cascade.

## 4. Necessary conditions
- An index intervention or test.
- At least one further intervention triggered by that intervention's effect or finding.
- Cumulative harm that can exceed benefit (assessed, not assumed); a triggered sequence with clear net benefit is appropriate escalation, not this class.

## 5. Required attributes
- `index_intervention_ref`, `steps[]` each with `trigger_ref` (adverse effect, finding) and `intervention_ref`, `time` of each step (A02), `benefit_estimate` and `harm_estimate` per step, `recognized` (whether the trigger was recognized as caused by a prior step).

## 6. Connections
- is_a BCSO:0091 Cascade (release parent).
- triggered by (BCSOR:105) BCSO:0149 Adverse effect: prescribing cascade.
- triggered by (BCSOR:105) BCSO:0362 Incidental finding: diagnostic cascade.
- mediated by (BCSOR:026) BCSO:0133 Intervention: each step.
- contributes to (BCSOR:025) BCSO:0270 Harm.
- contributes to (BCSOR:025) BCSO:0498 Treatment burden.
- inhibited by (BCSOR:111) BCSO:0795 Quaternary prevention.

## 7. Domain profile bindings
Not warranted: no external code identifies an intervention cascade; it is reconstructed from medication and procedure histories within a clinical profile.

## 8. Physiological exemplar
Prescribing cascade: an adverse drug effect is misinterpreted as a new condition and treated with another drug [S1, high]. Calcium-channel-blocker oedema followed by a loop diuretic is a documented cascade in older adults [S4, moderate]. Diagnostic cascade: an abnormal or incidental result leads to further tests and procedures with their own risks, often without benefit [S2, high] [S3, high]. In shock care, a large-volume fluid strategy can cause oedema and hypoxaemia that lead to diuretics and ventilation, an honest but disputed example [authoring judgment].

## 9. Failure and pathophysiology
Each step is locally reasonable; the failure is not attributing the trigger to the previous intervention (A15 in reverse: an association that is in fact causal is missed) [S1, high]. Momentum, anxiety and the availability of tests sustain diagnostic cascades [S2, moderate] [S3, moderate].

## 10. Observables and measurement
Prescription sequence symmetry analysis (a drug started soon after another more often than chance) detects prescribing cascades in claims data [S4, moderate]. At the bedside, a new problem that began after a new intervention is the signal [authoring judgment].

## 11. Temporal behaviour
Steps follow each other at the latency of the triggering effect (days to weeks for drug effects); cascades lengthen over months in multimorbidity [authoring judgment].

## 12. Clinical reasoning use
Question: is this new problem caused by something we did? It turns "add a treatment" into "stop or change the cause". Ignoring it lets a chain of drugs grow, each justified by the last. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Structured medication review against explicit criteria (STOPP/START) identifies potentially inappropriate prescribing, including drugs treating adverse effects of others [Evidence: expert consensus] [S5, moderate].
- Reviewing the index drug (for example dose reduction or switch of a dihydropyridine calcium-channel blocker) rather than adding a diuretic is the recommended response to drug-induced oedema [Evidence: expert consensus] [S1, moderate].

## 14. Non-biological realization
Auto-remediation loops in which each automated fix triggers an alert that triggers another automated fix, raising load and risk with each round [authoring judgment]. Mapping kind: control; TM0.

## 15. Mathematical representation
A directed chain a_0 → a_1 → … → a_n, each edge labelled with the trigger e_k (adverse effect or finding) and probability p_k that a_k causes e_k. Net value V_n = Σ_k (B_k − H_k). The class applies when n ≥ 1 and the expected cumulative harm Σ H_k can exceed Σ B_k. Breaking the chain at step k means recognizing e_k as caused by a_{k−1} and modifying a_{k−1} instead of adding a_k [authoring judgment].

## 16. Parameters and ranges
- cascade length (triggered interventions) | n_casc | 1 or more | count | [authoring judgment]

## 17. Computational realization
An `InterventionCascade` detector over the intervention log. RT07 (reasoning engine) checks whether a new problem's onset follows a recent intervention known to cause it and adds "adverse effect of a_{k−1}" to the differential (A11); RT08 (planner) proposes modifying the prior intervention before adding a new one; RT05 (semantic validator) refuses a new treatment order whose indication is a recognized adverse effect of an active intervention without a recorded justification. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Intervention cascade in its source basis; it bears on P017 ReassessmentRequired through the adverse responses that trigger each step.

## 19. Executable check
`check_cascade(log, new_order)` refuses a new order whose indication began within the known latency of an active intervention's listed adverse effect unless attribution was considered, and refuses a cascade record with fewer than one triggered step.

## 20. Falsifier
If the triggering effect would have occurred at the same time and rate without the prior intervention, the sequence was coincident escalation, not an intervention cascade.

## 21. Competency questions
- Did the problem treated by this intervention begin after another intervention known to cause it?
- What is the cumulative benefit and harm of the chain so far?
- Which earlier step should be modified to break the chain?

## 22. Axiom bindings
- A05 Action is not success: each step's action does not show net benefit.
- A15 Association non-equivalence: attribution of the trigger to the prior step needs a causal argument, not timing alone.
- A21 Adverse response monitoring: harms are monitored alongside benefits at each step.
- A51 Decision objective explicitness: the cumulative benefit-harm balance must be stated, not assumed.

## 23. Source register
- S1: Rochon PA and Gurwitz JH, 1997, Optimising drug treatment for elderly people: the prescribing cascade, BMJ 315(7115):1096 to 1099.
- S2: Mold JW and Stein HF, 1986, The cascade effect in the clinical care of patients, New England Journal of Medicine 314(8):512 to 514.
- S3: Deyo RA, 2002, Cascade effects of medical technology, Annual Review of Public Health 23:23 to 44.
- S4: Savage RD, Visentin JD, Bronskill SE et al., 2020, Evaluation of a common prescribing cascade of calcium channel blockers and diuretics in older adults with hypertension, JAMA Internal Medicine 180(5):643 to 651; details to confirm.
- S5: O'Mahony D, O'Sullivan D, Byrne S et al., 2015, STOPP/START criteria for potentially inappropriate prescribing in older people: version 2, Age and Ageing 44(2):213 to 218.

## 24. Known gaps and limitations
Release finding: "can exceed benefit" makes membership depend on a possibility, so nearly every triggered sequence qualifies; the definition would be more testable as "whose cumulative harms are not justified by benefit under a declared assessment". Wanted relation: "adverse effect of" from a trigger back to the intervention that caused it, to make each step's attribution a link; only BCSOR:048 has adverse effect exists, which runs from the intervention. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
