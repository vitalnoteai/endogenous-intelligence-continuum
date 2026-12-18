---
id: BCSO:0648
label: Permissive effect
module: M22
parent: BCSO:0146
constraints: A01, A14, A17
predicates: none
links:
  - BCSOR:115 BCSO:0525 | gates: the permissive signal gates whether the modulating signal can produce its full effect
  - BCSOR:041 BCSO:0144 | the permissive background signal is a precondition for the full effect of the other signal
  - BCSOR:126 BCSO:0652 | counteracts: recognising a permissive deficit counteracts the mechanism misdiagnosed as receiver resistance
  - BCSOR:027 BCSO:0653 | moderated by: the permissive signal sets the receiver's sensitivity to the other messenger
---
# BCSO:0648 Permissive effect

## 1. Identity
ID BCSO:0648, label Permissive effect, module M22 Signalling & Neuromodulation, parent BCSO:0146 Interaction (RC-3.0 draft addition, Tier 2).
Definition: "Interaction in which one signal is required for another signal to produce its full effect while producing little of that effect itself."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A relational entity: an interaction between two signals at a shared receiver and output. Parent Interaction BCSO:0146 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the permissive signal, the dependent signal, the shared output and the receiver: cortisol permitting catecholamine vasoconstriction; thyroid hormone permitting the growth response to growth hormone.
- Synergy BCSO:0427 and Potentiation BCSO:0423: the combined effect exceeds the reference combination; a permissive agent on its own produces little of the effect and is required rather than additive.
- Precondition BCSO:0144: the general class of states required before an action; a permissive effect is the signalling case.
- Signal resistance BCSO:0652: receivers respond less at adequate messenger concentration; a permissive deficit is one cause, and the distinction matters for treatment.

## 4. Necessary conditions
- Without the permissive signal, the dependent signal's effect is markedly reduced.
- The permissive signal alone produces little of that effect.
- Both act on the same declared output.

## 5. Required attributes
- `permissive_signal_ref`, `dependent_signal_ref`, `shared output`, `receiver_ref`, `threshold or adequacy criterion` for the permissive signal, `time` (A02).

## 6. Connections
- is_a BCSO:0146 Interaction (parent).
- gates (BCSOR:115) BCSO:0525 Modulation: the permissive signal is the check that lets a modulating signal act fully.
- requires precondition (BCSOR:041) BCSO:0144 Precondition: adequate permissive signalling is a precondition for the dependent effect.
- counteracts (BCSOR:126) BCSO:0652 Signal resistance: identifying a permissive deficit targets the mechanism that apparent resistance otherwise hides.
- moderated by (BCSOR:027) BCSO:0653 Signal sensitivity: the permissive signal acts by setting receiver sensitivity.

## 7. Domain profile bindings
Not warranted: permissive effect is a relation between signals, and clinical codes exist for the deficiency states rather than for the interaction itself.

## 8. Physiological exemplar
Glucocorticoids are required for the normal vasoconstrictor response of vascular smooth muscle to catecholamines and for normal cardiovascular reactivity, while cortisol itself is a weak vasoconstrictor; in adrenal insufficiency, hypotension is refractory to catecholamines until glucocorticoid is replaced [S1, high] [S2, high]. Thyroid hormone is similarly required for normal catecholamine responsiveness and for the growth response to growth hormone [S1, moderate].

## 9. Failure and pathophysiology
Loss of the permissive signal produces failure of the dependent response, typically presenting as unexpected non-response (catecholamine-refractory hypotension) rather than as the deficiency itself [S2, high]. Reasoning fails when such non-response is attributed to inadequate dose or to receptor resistance and the missing background signal is never checked [authoring judgment].

## 10. Observables and measurement
The permissive signal is measured directly (serum cortisol in nmol/L, free thyroxine in pmol/L), and the dependent response as the system output (vasopressor requirement, blood pressure). A response that appears only after replacement is the operational evidence of permissiveness [S2, moderate].

## 11. Temporal behaviour
Permissive glucocorticoid effects on vascular reactivity involve both rapid non-genomic and slower genomic components; clinically, blood pressure response to hydrocortisone in adrenal crisis is seen within hours [S2, moderate].

## 12. Clinical reasoning use
Question: is the missing response due to too little of the acting signal, or to absence of the background signal it needs? The error from ignoring it is escalating a vasopressor in a patient whose glucocorticoid signalling is inadequate [S2, high].

## 13. Intervention and pharmacological evidence
Intravenous hydrocortisone is recommended in adrenal crisis, where it restores catecholamine responsiveness [Evidence: guideline] [S3, high]. In septic shock with ongoing vasopressor requirement, intravenous corticosteroids are suggested and reduce the duration of vasopressor support [Evidence: guideline] [S4, high].

## 14. Non-biological realization
An enabling or gating condition: a background flag or signal must be set before a modulatory command has its full effect, so the command silently under-performs when the flag is clear [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
E = E_max(p) · c^n / (c^n + EC50^n) with E_max(p) increasing in the permissive signal level p and E_max(0) near zero, while the effect of p alone, E(p, c = 0), is near zero. Permissiveness is therefore an interaction on E_max (or on EC50) rather than an additive term. [authoring judgment]

## 16. Parameters and ranges
- random morning serum cortisol below which adrenal insufficiency is likely in a stable outpatient | C_cort_low | below about 83 | nmol/L | [S3, moderate]
- fraction of maximal dependent effect remaining when the permissive signal is absent | r_perm | low, near 0 | dimensionless | [authoring judgment]

## 17. Computational realization
A gate record `{permissive_signal, dependent_signal, output, adequacy_criterion}` consulted before attributing non-response to dose. RT05 refuses a resistance claim while a declared permissive signal is below its adequacy criterion; RT07 proposes checking the permissive signal when a response is absent at adequate exposure. [authoring judgment]

## 18. Predicate roles
No predicate names Permissive effect in its source basis. An unmet permissive requirement blocks P018 MechanismMatched for the dependent intervention and is a reason for P017 ReassessmentRequired [S5, high]. [authoring judgment]

## 19. Executable check
`validate_permissive(i)` refuses an interaction whose permissive signal produces most of the effect on its own (that is synergy or additivity), refuses one with no adequacy criterion, and refuses a non-response attributed to dose while the permissive signal is declared inadequate.

## 20. Falsifier
If the dependent signal produced its full declared effect with the permissive signal absent or fully blocked, the permissive relation claimed does not hold.

## 21. Competency questions
- Which background signal must be adequate for this intervention to work?
- Is this apparent resistance a permissive deficit?

## 22. Axiom bindings
- A01 Contextualized identity: the interaction is declared for a named receiver and output.
- A14 Causal-claim burden: permissiveness requires the replacement or blockade experiment, not co-occurrence.
- A17 Precondition enforcement: the adequacy of the permissive signal is a checkable precondition before escalation.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; adrenocortical and thyroid hormone chapters; edition and page to confirm.
- S2: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenocorticotropic hormone and adrenocortical steroids chapter; edition and page to confirm.
- S3: Bornstein SR et al., 2016, Diagnosis and treatment of primary adrenal insufficiency: an Endocrine Society clinical practice guideline, Journal of Clinical Endocrinology and Metabolism 101(2):364 to 389.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P017 and P018.

## 24. Known gaps and limitations
The BCSOR:126 counteracts link to Signal resistance BCSO:0652 is a stretch of that relation's declared range, which names a mechanism, mechanism hypothesis or pathological process: resistance is typed as a System state in this release, and there is no in-scope mechanism class for "apparent resistance from a permissive deficit". "Full effect" and "little of that effect" are not quantified in the definition, so the boundary with potentiation rests on the record's adequacy criterion and on r_perm. The cortisol threshold cited applies to stable outpatient assessment, not to critical illness, where binding-protein changes invalidate total cortisol thresholds.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
