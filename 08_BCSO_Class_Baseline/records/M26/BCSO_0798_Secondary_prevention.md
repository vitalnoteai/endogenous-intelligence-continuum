---
id: BCSO:0798
label: Secondary prevention
module: M26
parent: BCSO:0134
constraints: A14, A16, A21, A49
predicates: none
links:
  - BCSOR:002 BCSO:0797 | has process: screening is the detection process of secondary prevention
  - BCSOR:039 BCSO:0087 | secondary prevention targets a condition that is present but not yet manifest
  - BCSOR:044 BCSO:0220 | follows: it is applied after biological onset of the condition
  - BCSOR:044 BCSO:0095 | precedes: it acts before the condition produces manifestations
  - BCSOR:126 BCSO:0081 | counteracts: early treatment opposes the detected preclinical pathological process
  - BCSOR:046 BCSO:0269 | the expected response is a benefit in cause-specific mortality or morbidity, not only earlier diagnosis
  - BCSOR:048 BCSO:0392 | it has the adverse effect of overdiagnosis and overtreatment of conditions that would not have progressed
---
# BCSO:0798 Secondary prevention

## 1. Identity
ID BCSO:0798, label Secondary prevention, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0134 Preventive intervention. Tier 2.
Definition (RC-3.0 additions): "A preventive intervention that detects a condition in its preclinical phase and intervenes early to improve outcome."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A process with two parts: detection (screening) and early intervention. Parent Preventive intervention fits: it reduces the probability or impact of future dysfunction, here the manifest and late stages of an existing condition. [authoring judgment]

## 3. Scope and distinctions
An instance names the condition, the detection process, the early intervention, and the outcome to be improved. Examples: AAA screening with surveillance and elective repair; cervical screening with treatment of precancerous lesions; blood pressure screening with treatment of asymptomatic hypertension.
- Primary prevention BCSO:0793: before onset. Test: is the condition already biologically present?
- Tertiary prevention BCSO:0803: after the condition is established and manifest.
- Screening BCSO:0797: the detection part only; secondary prevention requires that early treatment follows and improves outcome.
- Recurrence-prevention BCSO:0164: after a first episode and recovery. Clinical usage calls statins after myocardial infarction "secondary prevention"; under this release that is recurrence-prevention or tertiary prevention (field 24).

## 4. Necessary conditions
- The condition has begun but has no manifestations yet.
- A detection step that finds it in that phase.
- An early intervention whose effect on outcome is better than treatment at clinical presentation. Without that, early detection only adds lead time.

## 5. Required attributes
- `condition_ref`, `detection_ref` (screening programme or test), `early_intervention_ref`, `target_outcome`, `expected_benefit` (with horizon and comparator: treatment at presentation), `overdiagnosis_estimate`, `population_ref`, `time` (A02).

## 6. Connections
- is_a BCSO:0134 Preventive intervention (RC-3.0 parent).
- has process (BCSOR:002) BCSO:0797 Screening: the AAA ultrasound scan.
- targets (BCSOR:039) BCSO:0087 Latent failure: an aneurysm present but silent.
- follows (BCSOR:044) BCSO:0220 Onset: the aneurysm exists.
- precedes (BCSOR:044) BCSO:0095 Manifestation: before rupture, pain or haemorrhage.
- counteracts (BCSOR:126) BCSO:0081 Pathological process: elective repair removes the expanding aneurysm before rupture.
- expected to produce (BCSOR:046) BCSO:0269 Benefit: fewer aneurysm-related deaths.
- has adverse effect (BCSOR:048) BCSO:0392 Overdiagnosis: small aneurysms that would never rupture, with operative risk if repaired.

## 7. Domain profile bindings
Not warranted: secondary prevention is a timing-defined level of prevention, and terminologies code the specific screening test and treatment rather than the level itself.

## 8. Physiological exemplar
Screen-detected abdominal aortic aneurysm: men aged 65 to 74 invited to ultrasound in MASS had about 42% fewer aneurysm-related deaths over four years, because aneurysms were followed and repaired electively instead of presenting as rupture with exsanguinating haemorrhage [S2, moderate]. Elective repair carries far lower mortality than repair after rupture, which is the reason early detection helps. [authoring judgment]

## 9. Failure and pathophysiology
Failure modes: the detected condition would not have progressed (overdiagnosis) [S3, high]; early treatment is no better than late; harms of early treatment outweigh benefit; and lead-time bias, where survival from diagnosis lengthens with no change in date of death [S4, high]. [authoring judgment]

## 10. Observables and measurement
Cause-specific mortality or morbidity in an invited versus uninvited population (randomized), stage distribution at diagnosis, and interval cases; survival from diagnosis is not a valid measure because of lead time and length bias [S4, high].

## 11. Temporal behaviour
Exploits the detectable preclinical phase, which differs by condition and person; benefit appears years after detection, harms (complications of early treatment) may appear at once [S4, high]. [authoring judgment]

## 12. Clinical reasoning use
Question: will finding and treating this condition before symptoms improve outcome? Ignoring the class treats detection as the goal; earlier diagnosis that changes nothing about outcome then looks like success [S3, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
AAA screening with elective repair reduced aneurysm-related mortality [Evidence: RCT] [S2, moderate]. The levels of prevention, with secondary prevention as early diagnosis and prompt treatment, were set out by Leavell and Clark [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
Latent-defect detection and early patching before user-visible failure: static analysis finds a vulnerability before exploitation and a patch is deployed; a disk with rising reallocated-sector counts is replaced before it fails. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Benefit B = P(bad outcome | treated at presentation) − P(bad outcome | detected and treated early) in the invited population over horizon H; net = B − P(harm of early treatment) − overdiagnosis cost. With lead time L: survival from diagnosis rises by L even if B = 0, so B is estimated from mortality, not survival.

## 16. Parameters and ranges
- MASS reduction in aneurysm-related mortality, invited men 65 to 74, 4 years | RRR_AAA_MASS | about 42 | percent | [S2, moderate]
- benefit of early over presentation-time treatment | B_secprev | P(outcome at presentation) − P(outcome early) | proportion | [S4, high]

## 17. Computational realization
A `SecondaryPrevention` pathway linking a screening programme to an early intervention and an outcome target. RT08 (planner) moves a screen-positive member through confirmation and early treatment; RT05 (semantic validator) refuses the label for a member with manifestations; RT09 (assurance kernel) requires benefit evidence on mortality or morbidity, not survival from diagnosis. [authoring judgment]

## 18. Predicate roles
No predicate names Secondary prevention. Its early intervention is checked by P018 MechanismMatched: treatment must target the detected pathological process, not only the screen result [S5, high]. [authoring judgment]

## 19. Executable check
`validate_secondary_prevention(x)` refuses an instance with no detection step, refuses one applied to a member already manifest, and refuses a benefit claim based on survival from diagnosis alone.

## 20. Falsifier
If conditions detected preclinically and treated early had the same cause-specific mortality as conditions treated at clinical presentation, the class's claim for that condition would be false.

## 21. Competency questions
- Is this condition present but not yet manifest in this member?
- Does early treatment improve outcome compared with treatment at presentation?
- How much of the detected burden is overdiagnosis?

## 22. Axiom bindings
- A14 Causal-claim burden: improved outcome from early treatment is a causal claim with trial evidence.
- A16 Intervention rationale: the early intervention references its target, expected response and monitoring.
- A21 Adverse response monitoring: overdiagnosis and treatment harms are tracked with benefit.
- A49 Estimand declaration: the effect is stated for an invited population, outcome and horizon.

## 23. Source register
- S1: Leavell HR and Clark EG, 1965, Preventive Medicine for the Doctor in His Community: An Epidemiologic Approach, 3rd edition, McGraw-Hill (levels of prevention; page to confirm).
- S2: Ashton HA et al. (Multicentre Aneurysm Screening Study Group), 2002, The Multicentre Aneurysm Screening Study (MASS) into the effect of abdominal aortic aneurysm screening on mortality in men: a randomised controlled trial, Lancet 360(9345):1531 to 1539.
- S3: Welch HG and Black WC, 2010, Overdiagnosis in cancer, Journal of the National Cancer Institute 102(9):605 to 613.
- S4: Raffle AE and Gray JAM, 2007, Screening: Evidence and Practice, Oxford University Press (page to confirm).
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P018.

## 24. Known gaps and limitations
Release finding: clinical cardiology uses "secondary prevention" for prevention of recurrence after a first event (statins, antiplatelets after myocardial infarction). Under this release that is Recurrence-prevention BCSO:0164 or Tertiary prevention BCSO:0803, so a mapping from clinical documents must not translate "secondary prevention" by label (homonym). Wanted link: BCSOR:039 BCSO:0806 Detectable preclinical phase, Tier 3 (the window the intervention exploits); Latent failure BCSO:0087 is the nearest in-scope target. The definition says "intervenes early" but not "with better outcome than later intervention"; the record makes that a necessary condition, since without it the class is screening alone.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
