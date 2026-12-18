---
id: BCSO:0795
label: Quaternary prevention
module: M26
parent: BCSO:0134
constraints: A21, A32, A36, A51
predicates: none
links:
  - BCSOR:039 BCSO:0392 | quaternary prevention targets overdiagnosis, labelling conditions that would never have caused harm
  - BCSOR:111 BCSO:0350 | inhibits: it stops cascades in which one test or treatment triggers the next without net benefit
  - BCSOR:040 BCSO:0270 | it is justified by an assessment that the harms of the forgone intervention exceed its benefits
  - BCSOR:059 BCSO:0452 | it is governed by the principle of nonmaleficence (first, do no harm)
  - BCSOR:126 BCSO:0081 | counteracts: it opposes the iatrogenic pathological process that excess intervention would start
---
# BCSO:0795 Quaternary prevention

## 1. Identity
ID BCSO:0795, label Quaternary prevention, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0134 Preventive intervention. Tier 2.
Definition (RC-3.0 additions): "Action to protect a system from overdiagnosis and overtreatment by avoiding interventions whose harms exceed their benefits."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process, often realized as a decision to refrain or to stop, rather than as a positive act. Parent Preventive intervention fits in that it reduces the probability of future harm, here iatrogenic harm; it fits less well in that its typical realization is an omission (see field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the intervention avoided or withdrawn, the harm it would cause, the benefit it would bring, and the assessment that harm exceeds benefit for this system. Examples: not starting aspirin for primary prevention in a healthy older adult; not screening a low-risk person outside a programme's age range; not titrating a vasopressor above a MAP target with no added benefit.
- De-escalation BCSO:0415: a planned reduction of an intervention already in use; quaternary prevention also covers never starting. Test: was the intervention already running?
- Watchful waiting BCSO:0396: defers action while time adds diagnostic evidence; quaternary prevention may decide against action without planned reassessment.
- Overdiagnosis BCSO:0392: an outcome assessment; quaternary prevention is the action against it.
- Futility assessment BCSO:0490: judges that an intervention cannot achieve a goal; quaternary prevention also applies when the intervention could work but its harms outweigh the gain.
- Palliative intervention BCSO:0138: changes goals; quaternary prevention keeps goals and avoids harm.

## 4. Necessary conditions
- A candidate intervention that is available and could be applied.
- An assessment that expected harm exceeds expected benefit for this system. Without the comparison it is mere inaction.
- An action (refraining, withdrawing, or declining to test) that follows from the assessment.

## 5. Required attributes
- `intervention_avoided_ref`, `expected_benefit`, `expected_harm`, `assessment_ref`, `basis` (trial, guideline, individual factors), `decision_record_ref`, `reassessment_trigger` (if any), `time` (A02).

## 6. Connections
- is_a BCSO:0134 Preventive intervention (RC-3.0 parent).
- targets (BCSOR:039) BCSO:0392 Overdiagnosis: a screen-detected indolent cancer, or a labelled condition that would never cause symptoms.
- inhibits (BCSOR:111) BCSO:0350 Intervention cascade: an incidental finding leads to imaging, biopsy and complications.
- justified by (BCSOR:040) BCSO:0270 Harm: the harm assessment of the avoided intervention, compared with its benefit.
- governed by (BCSOR:059) BCSO:0452 Ethical principle: nonmaleficence.
- counteracts (BCSOR:126) BCSO:0081 Pathological process: the iatrogenic process (bleeding on aspirin, arrhythmia on excess catecholamine) that the avoided intervention would start.

## 7. Domain profile bindings
Not warranted: quaternary prevention is a decision stance applied to any intervention, and terminologies code the specific procedure not done (a refusal or not-indicated code), not the stance.

## 8. Physiological exemplar
In septic shock, targeting a mean arterial pressure of 80 to 85 mmHg rather than 65 to 70 mmHg with vasopressors did not reduce 28-day mortality and was associated with more atrial fibrillation (SEPSISPAM) [S4, high]. Restraint at the lower target is quaternary prevention in an acute setting: more noradrenaline adds alpha-1 vasoconstriction and beta-1 chronotropy with harms and no outcome gain. In primary care, not starting aspirin for primary prevention in healthy older adults avoids an excess of major haemorrhage without loss of cardiovascular benefit [S3, high]. [authoring judgment]

## 9. Failure and pathophysiology
Failure in both directions: under-restraint (overdiagnosis and overtreatment, intervention cascades) [S2, high], and over-restraint, where a needed intervention is withheld under the label of avoiding overtreatment. Reasoning failure: counting only the benefits of intervention and the harms of inaction. [authoring judgment]

## 10. Observables and measurement
Measured indirectly: rates of low-value tests and treatments, overdiagnosis estimates (excess incidence in screened versus unscreened populations without a matching fall in late-stage disease or mortality), adverse events from interventions with no indication [S2, high].

## 11. Temporal behaviour
Applied at each decision point; harms avoided may be immediate (procedural complications) or delayed (labelling, long-term drug harm). Overdiagnosis becomes visible only over years of follow-up [S2, moderate].

## 12. Clinical reasoning use
Question: will this test or treatment do more good than harm for this system now? Ignoring the class treats every available intervention as indicated and every abnormality as warranting action [S1, high]. In shock, ignoring it pushes pressors past target because a higher number looks better. [authoring judgment]

## 13. Intervention and pharmacological evidence
A higher MAP target in septic shock did not lower mortality and increased atrial fibrillation [Evidence: RCT] [S4, high]. Aspirin for primary prevention in adults 70 or older increased major haemorrhage without cardiovascular benefit [Evidence: RCT] [S3, high]. Overdiagnosis is substantial in some cancer screening programmes, notably prostate, breast and thyroid [Evidence: observational] [S2, moderate].

## 14. Non-biological realization
Restraint against unnecessary retraining, over-patching or over-alerting that destabilizes a working system: a change board declines a risky change to a stable service whose expected gain is small, or an alert threshold is raised to stop alert fatigue. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For candidate intervention a on system s: Net(a, s) = E[benefit(a, s)] − E[harm(a, s)] over horizon H under a declared value model. Quaternary prevention is the decision rule: if Net(a, s) < 0 (or below a declared margin δ), choose "not a" and record the assessment.

## 16. Parameters and ranges
- SEPSISPAM low MAP target range | MAP_target_low_SEPSISPAM | 65 to 70 | mmHg | [S4, high]
- SEPSISPAM high MAP target range | MAP_target_high_SEPSISPAM | 80 to 85 | mmHg | [S4, high]
- ASPREE hazard ratio for major haemorrhage, aspirin versus placebo | HR_bleed_ASPREE | about 1.38 | ratio | [S3, high]

## 17. Computational realization
A `QuaternaryPrevention` decision record linking an avoided intervention to its harm and benefit assessments. RT08 (planner) computes net benefit for candidate actions and proposes refraining when negative; RT09 (assurance kernel) records the decision with its basis so omission is auditable; RT05 (semantic validator) refuses a "not done" with no assessment attached. [authoring judgment]

## 18. Predicate roles
No predicate names Quaternary prevention. Its output is a negative result of P007 ActionAdmissible for the avoided action on harm grounds, and it checks P018 MechanismMatched: an intervention with no maintained mechanism to act on is a candidate for avoidance [S5, high]. [authoring judgment]

## 19. Executable check
`validate_quaternary(x)` refuses an instance with no named intervention avoided, refuses one with no benefit-harm assessment, and refuses an omission of an intervention marked as hard-indicated (for example a life-saving transfusion in exsanguination) without an explicit authorized exception.

## 20. Falsifier
If systems where interventions with assessed net harm were avoided fared no better on harm and no worse on benefit than systems where they were given, the class's premise would fail for that domain.

## 21. Competency questions
- Which candidate interventions have expected harms that exceed expected benefits here?
- Is this abnormality likely to be overdiagnosis?
- Was the decision to refrain recorded with its assessment?

## 22. Axiom bindings
- A21 Adverse response monitoring: harms of intervention are weighed alongside benefits.
- A32 Safety priority: avoiding iatrogenic harm takes precedence over performance targets with no outcome gain.
- A36 Reversibility awareness: irreversible harms (a labelled diagnosis, surgery) raise the threshold for intervention.
- A51 Decision objective explicitness: the decision states objective, benefits, harms and authority.

## 23. Source register
- S1: Jamoulle M, 2015, Quaternary prevention, an answer of family doctors to overmedicalization, International Journal of Health Policy and Management 4(2):61 to 64.
- S2: Welch HG and Black WC, 2010, Overdiagnosis in cancer, Journal of the National Cancer Institute 102(9):605 to 613.
- S3: McNeil JJ et al. (ASPREE Investigator Group), 2018, Effect of aspirin on cardiovascular events and bleeding in the healthy elderly, New England Journal of Medicine 379(16):1509 to 1518.
- S4: Asfar P et al. (SEPSISPAM Investigators), 2014, High versus low blood-pressure target in patients with septic shock, New England Journal of Medicine 370(17):1583 to 1593.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P018.

## 24. Known gaps and limitations
Release finding: the parent Preventive intervention (an Intervention, a Process) fits awkwardly because the typical realization is an omission; a parent "Decision policy" (like Watchful waiting BCSO:0396) or a dual typing would be more honest. Jamoulle's original definition also includes protecting patients from medical interventions that are ethically unacceptable; the release definition keeps only the harm-benefit test. Applying the class to acute care (pressor targets) is an extension of a primary care concept [authoring judgment]. Wished relation: "refrains from / withheld in" (decision to the intervention not done). Counteracts (BCSOR:126) is used against a prospective iatrogenic process, not a diagnosed maintained mechanism, which stretches its semantics.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
