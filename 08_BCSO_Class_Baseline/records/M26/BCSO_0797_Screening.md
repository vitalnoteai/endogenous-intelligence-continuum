---
id: BCSO:0797
label: Screening
module: M26
parent: BCSO:0119
constraints: A12, A21, A45, A50
predicates: none
links:
  - BCSOR:002 BCSO:0798 | process of: screening is the detection process within secondary prevention
  - BCSOR:112 BCSO:0113 | tests: each screen tests the hypothesis that an apparently healthy member has a preclinical condition
  - BCSOR:117 BCSO:0374 | has quality: the screening test's sensitivity for the preclinical condition
  - BCSOR:117 BCSO:0375 | has quality: the screening test's specificity, which drives false positives at low prevalence
  - BCSOR:027 BCSO:0778 | the yield and positive predictive value of screening are moderated by the prevalence in the screened population
  - BCSOR:048 BCSO:0392 | screening has the adverse effect of overdiagnosis, detecting conditions that would never have caused harm
  - BCSOR:118 BCSO:0800 | has member: a programme invites a defined subpopulation (for example men aged 65)
---
# BCSO:0797 Screening

## 1. Identity
ID BCSO:0797, label Screening, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0119 Diagnostic test. Tier 2.
Definition (RC-3.0 additions): "A diagnostic test applied systematically to members of a population without manifestations to identify those likely to have a preclinical condition."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A planned process: a test applied as a programme to people who have no manifestations. Parent Diagnostic test fits for the test act; a screening programme also includes invitation, follow-up and treatment pathways, which the parent does not cover (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the condition, the test and positivity criterion, the invited population, the interval, and the pathway after a positive result. Examples: ultrasound screening for abdominal aortic aneurysm in men aged 65; mammography; neonatal blood-spot screening.
- Diagnostic test BCSO:0119 (parent): usually prompted by manifestations. Test: were there manifestations prompting the test?
- Case finding: opportunistic testing of individuals seen for other reasons; not systematic.
- Surveillance BCSO:0801: monitors health events in a population for public health action; screening classifies individuals for their own follow-up.
- Triage BCSO:0380: prioritizes people who already present.
- Incidental finding BCSO:0362: a finding not sought; screening seeks a named condition.

## 4. Necessary conditions
- Members tested have no manifestations of the condition.
- Systematic application to a defined population, not ad hoc.
- A target preclinical condition with a positivity criterion and a pathway for positives.

## 5. Required attributes
- `condition_ref`, `test_ref`, `positivity_criterion`, `invited_population_ref`, `interval`, `sensitivity`, `specificity`, `expected_prevalence`, `follow_up_pathway_ref`, `uptake`, `programme_evaluation_ref`, `time` (A02).

## 6. Connections
- is_a BCSO:0119 Diagnostic test (RC-3.0 parent).
- process of (BCSOR:002) BCSO:0798 Secondary prevention: detection that enables early treatment.
- tests (BCSOR:112) BCSO:0113 Hypothesis: "this man has an aortic aneurysm of 3.0 cm or more".
- has quality (BCSOR:117) BCSO:0374 Diagnostic sensitivity and BCSO:0375 Diagnostic specificity of the ultrasound measurement.
- moderated by (BCSOR:027) BCSO:0778 Prevalence: the same test has a lower positive predictive value in a lower-prevalence population.
- has adverse effect (BCSOR:048) BCSO:0392 Overdiagnosis: small aneurysms or indolent cancers that would never have caused harm.
- has member (BCSOR:118) BCSO:0800 Subpopulation: the invited cohort.

## 7. Domain profile bindings
Not warranted: screening tests are coded by their specific procedure (SNOMED CT, LOINC for the test), and the screening intent is carried by programme context rather than one general code.

## 8. Physiological exemplar
Abdominal aortic aneurysm screening links directly to the haemorrhage exemplar: rupture causes exsanguinating haemorrhage with high mortality. In the MASS trial, inviting men aged 65 to 74 to a single ultrasound scan reduced aneurysm-related mortality by about 42% over four years [S2, moderate]. Screen-detected aneurysms enter surveillance or elective repair before rupture. [authoring judgment]

## 9. Failure and pathophysiology
Failure modes: false negatives (false reassurance), false positives (anxiety, invasive follow-up), overdiagnosis and overtreatment [S3, high]; low uptake, especially in groups at highest risk; and apparent benefit from biases, as lead time and length bias lengthen survival from diagnosis without changing mortality [S4, high]. [authoring judgment]

## 10. Observables and measurement
Programme performance: uptake, detection rate, positive predictive value, interval cancer or interval event rate, and the outcome that matters, cause-specific mortality in invited versus uninvited populations from randomized trials [S4, high].

## 11. Temporal behaviour
Repeated at intervals matched to the speed of progression through the detectable preclinical phase; a single scan suffices for AAA in many programmes because aneurysm development after 65 in a normal aorta is uncommon [S2, moderate]. Mortality benefit appears years after the start of screening. [authoring judgment]

## 12. Clinical reasoning use
Question: should this asymptomatic person be tested, and what does a positive or negative result mean at this prevalence? Ignoring the class applies diagnostic-test predictive values from symptomatic populations to screening, overestimating PPV, and counts screen-detected cases as benefits without asking whether they would have caused harm [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Invitation to AAA ultrasound screening reduced aneurysm-related mortality in men aged 65 to 74 [Evidence: RCT] [S2, moderate]. Breast screening by mammography reduced breast cancer mortality by about 20% in women invited, at the cost of overdiagnosis [Evidence: RCT] [S5, moderate]. Criteria for screening (important condition, recognizable latent stage, acceptable test, effective treatment) were set out by Wilson and Jungner [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
Proactive fleet-wide scans, canary probes or fuzzing that look for latent defects in apparently healthy instances; false-positive alerts and remediation of harmless anomalies are the analogue of overdiagnosis. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With prevalence p of the preclinical condition in the invited population, sensitivity Se, specificity Sp: PPV = Se·p / (Se·p + (1 − Sp)(1 − p)); NPV = Sp(1 − p) / (Sp(1 − p) + (1 − Se)p). Benefit = reduction in cause-specific mortality among invited; overdiagnosis fraction = excess screen-detected cases / screen-detected cases. Lead time L = t_clinical − t_screen.

## 16. Parameters and ranges
- positive predictive value at prevalence p | PPV_screen | Se·p / (Se·p + (1 − Sp)(1 − p)) | proportion | [S4, high]
- MASS reduction in aneurysm-related mortality, invited men 65 to 74, 4 years | RRR_AAA_MASS | about 42 | percent | [S2, moderate]
- relative reduction in breast cancer mortality, invited to mammography | RRR_breast_UKpanel | about 20 | percent | [S5, moderate]

## 17. Computational realization
A `ScreeningProgramme` plan with condition, test, population, interval and pathway, and a `ScreeningTest` act per member. RT05 (semantic validator) refuses applying a screening code to a member with manifestations (that is a diagnostic test); RT08 (planner) schedules invitations and follow-up; RT03 (ontology and profile resolver) supplies prevalence-appropriate predictive values (A45). [authoring judgment]

## 18. Predicate roles
No predicate names Screening. A positive screen is evidence whose sufficiency P006 EvidenceSufficient judges before diagnostic confirmation is ordered; a screen result alone does not satisfy evidence for treatment [S6, high]. [authoring judgment]

## 19. Executable check
`validate_screening(x)` refuses an instance on a member recorded with manifestations of the target condition, refuses one with no positivity criterion or follow-up pathway, and refuses a PPV taken from a symptomatic population when the screened prevalence differs.

## 20. Falsifier
If populations invited to a screening programme had cause-specific mortality no lower than uninvited populations in adequately powered trials, the programme's claim to secondary prevention would fail for that condition.

## 21. Competency questions
- Does this member meet the programme's invitation criteria and have no manifestations?
- What is the PPV of a positive result at this prevalence?
- What proportion of screen-detected cases are likely to be overdiagnosed?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a negative screen is not reported as "no disease".
- A21 Adverse response monitoring: harms (false positives, overdiagnosis) are monitored with benefits.
- A45 Reference contextuality: positivity criteria and predictive values name their population.
- A50 Transportability burden: trial results are transported to a new population with declared assumptions.

## 23. Source register
- S1: Wilson JMG and Jungner G, 1968, Principles and Practice of Screening for Disease, Public Health Papers 34, World Health Organization, Geneva.
- S2: Ashton HA et al. (Multicentre Aneurysm Screening Study Group), 2002, The Multicentre Aneurysm Screening Study (MASS) into the effect of abdominal aortic aneurysm screening on mortality in men: a randomised controlled trial, Lancet 360(9345):1531 to 1539.
- S3: Welch HG and Black WC, 2010, Overdiagnosis in cancer, Journal of the National Cancer Institute 102(9):605 to 613.
- S4: Raffle AE and Gray JAM, 2007, Screening: Evidence and Practice, Oxford University Press (page to confirm).
- S5: Independent UK Panel on Breast Cancer Screening, 2012, The benefits and harms of breast cancer screening: an independent review, Lancet 380(9855):1778 to 1786.
- S6: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006.

## 24. Known gaps and limitations
Release finding: the parent Diagnostic test (a test act selected to discriminate among hypotheses) covers one screening test but not the programme (invitation, pathway, quality assurance) that distinguishes screening; a parent "Planned process" with a has-part test, or a separate "Screening programme" class, would be clearer. The definition says "population without manifestations" though the test is applied to members; the record reads it as members without manifestations. Wanted link: BCSOR:074 BCSO:0806 Detectable preclinical phase, Tier 3 (screening exploits that window; observes is the nearest relation). Has member (BCSOR:118) is used from a programme to its cohort, a stretch since screening is a process, not a collection. The MASS percentage is from memory of the paper's abstract; grade kept moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
