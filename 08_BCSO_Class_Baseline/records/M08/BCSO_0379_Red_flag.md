---
id: BCSO:0379
label: Red flag
module: M08
parent: BCSO:0098
constraints: A11, A12, A32
predicates: P017
links:
  - BCSOR:102 BCSO:0289 | indicator of: the finding indicates a possible hazardous, time-critical state
  - BCSOR:029 BCSO:0113 | evidence for: it raises the probability of a serious hypothesis that must stay in the differential
  - BCSOR:106 BCSO:0154 | satisfies: the finding meets a declared escalation criterion
  - BCSOR:057 BCSO:0177 | escalates to: specified evaluation or escalation regardless of the working diagnosis
  - BCSOR:117 BCSO:0387 | has quality: its diagnostic accuracy, often modest, which must be declared
---
# BCSO:0379 Red flag

## 1. Identity
ID BCSO:0379, label Red flag, module M08 Diagnostic Reasoning, release parent BCSO:0098 Finding (RC-3.0 draft, Tier 1).
Definition: "A finding that substantially raises the probability of a serious time-critical condition and mandates specified evaluation or escalation regardless of the working diagnosis."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A finding with a declared role: it carries an epistemic claim (raises probability) and a normative one (mandates action). It is a finding-in-a-rule; the same observation is a red flag only under a profile that names it so. Parent Finding fits. [authoring judgment]

## 3. Scope and distinctions
Instances: in suspected sepsis, heart rate above 130 beats/min, respiratory rate 25 per minute or more, systolic pressure 90 mmHg or less, non-blanching rash, or no urine for 18 hours (NICE high-risk criteria); in trauma, systolic pressure below 90 mmHg or shock index ≥ 1.0 with suspected bleeding; in headache, sudden thunderclap onset.
- Finding BCSO:0098, Sign BCSO:0189, Symptom BCSO:0190: generic observations; a red flag adds the mandate.
- Alert BCSO:0373: a message; a red flag is the finding that may trigger one.
- Escalation criterion BCSO:0154: the rule; the red flag satisfies it.
- Can't-miss hypothesis (BCSO:0383, Tier 2): the hypothesis kept alive because missing it is unacceptable; the red flag is evidence that raises it.

## 4. Necessary conditions
- An observed finding on the case.
- A named serious, time-critical condition whose probability it raises (declared LR+ or expert-consensus link).
- A mandated evaluation or escalation that applies regardless of the working diagnosis. Without the mandate it is merely a positive finding.

## 5. Required attributes
- `finding_ref`, `observed_at` (A02), `target_condition`, `lr_positive` or `evidence_basis`, `mandated_action`, `action_deadline`, `profile_ref` (which guideline names it), `override_record` if the mandate was not followed.

## 6. Connections
- is_a BCSO:0098 Finding (release parent).
- indicator of (BCSOR:102) BCSO:0289 Hazardous state.
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: the serious condition.
- satisfies (BCSOR:106) BCSO:0154 Escalation criterion.
- escalates to (BCSOR:057) BCSO:0177 Escalation.
- has quality (BCSOR:117) BCSO:0387 Diagnostic accuracy.
- Incoming: BCSO:0374 Diagnostic sensitivity is a quality of it.

## 7. Domain profile bindings
Not warranted: red-flag status depends on the guideline and presenting problem; the underlying finding may be coded (SNOMED CT), but the flag role has no code.

## 8. Physiological exemplar
NICE NG51 lists high-risk criteria in suspected sepsis, including heart rate above 130 beats/min, respiratory rate 25 per minute or more, systolic pressure 90 mmHg or less, non-blanching rash, mottled or ashen skin and no urine output for 18 hours; any one mandates immediate senior review and treatment within an hour [S1, high]. In trauma, a falling heart rate in a hypotensive bleeding patient is a red flag for phase II decompensation, not recovery [S2, moderate]. A positive FAST with hypotension mandates surgical haemorrhage control regardless of the working diagnosis [S3, high].

## 9. Failure and pathophysiology
Red flags fail in two directions. Many have low specificity and some low sensitivity: for low back pain, most single red flags have poor diagnostic accuracy for malignancy or fracture and, used alone, trigger many unnecessary investigations [S4, high]. The opposite failure is pattern-recognition closure: the working diagnosis (for example "anxiety" with tachycardia) explains away a red flag. [authoring judgment] Beta-blocked patients may never reach the heart-rate flag. [authoring judgment]

## 10. Observables and measurement
The underlying finding's measurement (heart rate, blood pressure, urine output, rash). The red flag's value is measured by its LR+ for the target condition and by the proportion of serious cases that showed it (sensitivity) [S4, high].

## 11. Temporal behaviour
Red flags are time-critical: the mandate carries a deadline (for example within 1 hour for antibiotics in high-risk sepsis) [S1, high]. A flag present at one time and absent later does not cancel the mandate unless the profile says so. [authoring judgment]

## 12. Clinical reasoning use
Question: is there a finding here that obliges me to act or escalate whatever I think is going on? It is a safety override against anchoring and premature closure. The error from ignoring it is a missed time-critical diagnosis; the error from overusing it is cascades of low-yield testing [S4, high].

## 13. Intervention and pharmacological evidence
In high-risk sepsis, intravenous antimicrobials within one hour and senior review are mandated by guideline [Evidence: guideline] [S1, high]. In septic shock with persisting hypotension after fluid, noradrenaline to a MAP target of 65 mmHg is recommended [Evidence: guideline] [S5, high].

## 14. Non-biological realization
A critical signature (for example a data-loss indicator or a privilege escalation event) that bypasses normal triage routing and forces a page to a senior engineer whatever the current incident hypothesis. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
RedFlag(f, c, a) ⇔ observed(f) ∧ LR+(f; c) ≥ λ (or consensus link) ∧ mandates(f, a). Rule: observed(f) → Obligation(a, deadline) independent of argmax P(h | E). Post-test odds of c = prior odds × LR+(f; c). [authoring judgment]

## 16. Parameters and ranges
- sepsis high-risk heart rate | HR_flag | above 130 | beats/min | [S1, high]
- sepsis high-risk respiratory rate | RR_flag | 25 or more | breaths/min | [S1, high]
- sepsis high-risk systolic pressure | SBP_flag | 90 or less | mmHg | [S1, high]
- septic shock MAP target with vasopressor | MAP_target | 65 | mmHg | [S5, high]

## 17. Computational realization
A `RedFlag` rule in the profile maps a finding to a target condition, a mandated action and a deadline. When RT05 (semantic validator) sees the finding, RT07 (reasoning engine) must keep the target condition in the differential, and RT11 (monitor) opens the mandated obligation; RT09 (assurance kernel) blocks closure of the episode with an unaddressed red flag unless an authorized override is recorded. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired: a red flag is material new evidence that reopens the maintained differential and forces reassessment regardless of the working diagnosis. P017 does not name BCSO:0379 in its source basis; the binding is by role. [authoring judgment]

## 19. Executable check
`check_red_flag(case)` lists all profile red flags present. It refuses to close the encounter or the differential while a red flag's mandated action is neither done nor overridden with a recorded authority and reason, and refuses removal of the target condition from the differential on the strength of the working diagnosis alone.

## 20. Falsifier
If cases with a declared red flag had the same rate of the target serious condition as matched cases without it (LR+ near 1) in the intended population, the finding would not be a red flag for that condition there.

## 21. Competency questions
- Which red flags are present, and which mandated actions remain open?
- Which serious conditions must stay in the differential because of them?
- How informative is this red flag (LR+) in this setting?

## 22. Axiom bindings
- A11 Differential preservation: the serious condition stays representable until excluded.
- A12 Uncertainty explicitness: an unexplained red flag is not collapsed into "normal".
- A32 Safety priority: the mandate dominates the efficiency of following the working diagnosis.

## 23. Source register
- S1: National Institute for Health and Care Excellence, 2016 (updated 2024), Suspected sepsis: recognition, diagnosis and early management, NICE guideline NG51; high-risk criteria and timing; check current version.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons; shock and abdominal trauma chapters; edition and page to confirm.
- S4: Downie A et al., 2013, Red flags to screen for malignancy and fracture in patients with low back pain: systematic review, BMJ 347:f7095.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: the definition requires that a red flag "substantially raises the probability", but many guideline red flags are consensus items with unmeasured or low LR+ (S4); the record allows a consensus basis and asks for the LR+ when known. Can't-miss hypothesis BCSO:0383 is Tier 2 (wanted link: BCSOR:029 BCSO:0383, Tier 2), and Acuity BCSO:0381 is Tier 2 (wanted link: BCSOR:102 BCSO:0381, Tier 2).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
