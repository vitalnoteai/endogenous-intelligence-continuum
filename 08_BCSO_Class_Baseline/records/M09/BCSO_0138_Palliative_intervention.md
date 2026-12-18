---
id: BCSO:0138
label: Palliative intervention
module: M09
parent: Intervention
constraints: A38, A51, A52
predicates: none
links:
  - BCSOR:039 BCSO:0190 | targets: a palliative intervention aims at symptoms and burden
  - BCSOR:040 BCSO:0271 | justified by: its justification rests on the person's stated preferences and valued outcomes
  - BCSOR:089 BCSO:0267 | has utility: the valued outcome is represented as a declared utility, not as mechanism reversal
  - BCSOR:046 BCSO:0147 | expected to produce: the expected response is reduced burden or improved valued outcome
  - BCSOR:059 BCSO:0193 | governed by: the agreed care plan frames which outcomes count
---
# BCSO:0138 Palliative intervention

## 1. Identity
ID BCSO:0138, label Palliative intervention, module M09 Intervention & Treatment Logic, RC-3.0 parent Intervention (BCSO:0133).
RC-3.0 definition: "An intervention intended to reduce burden or improve a valued outcome without requiring reversal of the primary mechanism."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, an intervention classified by intent: burden or valued outcome rather than mechanism. Parent Intervention fits. [authoring judgment]

## 3. Scope and distinctions
An instance aims at burden or a valued outcome while accepting that the primary mechanism will not be reversed: opioid analgesia for pain in advanced cancer; haemostatic radiotherapy to reduce bleeding from an inoperable tumour; comfort-focused care for a patient with non-survivable injuries.
- Supportive intervention BCSO:0136: preserves function or viability to bridge to correction or recovery. Palliative intervention has no such bridge requirement.
- Corrective intervention BCSO:0135: aims to reverse or contain the mechanism. Haemostatic radiotherapy contains bleeding locally but is palliative when the cancer is not curable; the declared intent decides.
- Palliative care as a service is broader than one intervention; it may include corrective and supportive actions.

## 4. Necessary conditions
- A declared burden or valued outcome as target.
- No requirement to reverse the primary mechanism.
- The valued outcome is set by the person or an authorized proxy, not inferred only from physiology.

## 5. Required attributes
- `burden_or_outcome_ref`, `preference_source` (person, proxy, documented directive), `primary_mechanism_ref` with reversal status, `expected_effect_on_burden`, `hazards`, plus the Intervention attributes.

## 6. Connections
- is_a BCSO:0133 Intervention (release parent).
- targets (BCSOR:039) BCSO:0190 Symptom: pain, dyspnoea, distress, visible bleeding.
- justified by (BCSOR:040) BCSO:0271 Preference: the person's priorities about comfort, time and place.
- has utility (BCSOR:089) BCSO:0267 Utility: quality of life or symptom relief as the scored outcome.
- expected to produce (BCSOR:046) BCSO:0147 Expected response: pain score reduced, bleeding episodes fewer.
- governed by (BCSOR:059) BCSO:0193 Care plan: the agreed goals of care.

## 7. Domain profile bindings
Not warranted: palliative intent is a neutral classification, and clinical profiles code specific procedures and drugs without recording intent.

## 8. Physiological exemplar
The haemorrhage exemplar fits only at its edge: in a patient with non-survivable injuries, or one who declines transfusion, care may shift from correcting bleeding to relieving distress. A cleaner example: palliative care is defined as an approach that improves quality of life for patients and families facing life-threatening illness through prevention and relief of suffering [S1, high]; in metastatic non-small-cell lung cancer, early palliative care alongside oncology improved quality of life and was associated with longer median survival (11.6 versus 8.9 months) [S2, moderate].

## 9. Failure and pathophysiology
Palliative interventions fail by not relieving burden, by adding burden (opioid sedation beyond what the person wanted) or by misjudging the person's values. The reasoning failure is treating palliation as failure of care, or importing a mechanism-reversal objective the person did not choose (A51, A52). [authoring judgment]

## 10. Observables and measurement
Patient-reported outcomes: pain or symptom scores on declared scales, quality-of-life instruments, distress ratings; observer scales when the patient cannot report [S2, moderate] [authoring judgment].

## 11. Temporal behaviour
Effect is judged over the person's remaining time horizon; benefit may be immediate (analgesia within minutes) or over weeks (radiotherapy). [authoring judgment]

## 12. Clinical reasoning use
Question: what outcome does the person value, and does this action improve it without requiring cure? The error from ignoring the class is judging every action by mechanism reversal, leading to burdensome treatment the person did not want. [authoring judgment]

## 13. Intervention and pharmacological evidence
Early integrated palliative care in metastatic non-small-cell lung cancer improved quality of life and mood compared with standard oncology care [Evidence: RCT] [S2, moderate].

## 14. Non-biological realization
Keeping a legacy system usable for its remaining users (workarounds, reduced features) while it is retired rather than repaired. Mapping kind: heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
Choose a maximizing E[U(outcome) | a] under the person's declared utility U, where U need not include reversal of the mechanism δ; no constraint E[δ(t_end) | a] < δ(t_start) is imposed. Trade-offs between length and quality of life are made explicit in U (A38).

## 16. Parameters and ranges
Not warranted: palliative targets are person-specific valued outcomes, so no general numeric range applies to the class.

## 17. Computational realization
A `PalliativeIntervention` linked to a declared preference record and care plan. RT08 (planner) evaluates options under the person's declared utility; RT09 (assurance kernel) refuses a recommendation that substitutes a default objective for the person's declared one, and requires the authority of the person or proxy (A25). [authoring judgment]

## 18. Predicate roles
No release predicate names Palliative intervention. As an intervention it is the action argument of P007 ActionAdmissible [S3, high]. P018 MechanismMatched allows a "policy relation" in place of a mechanism, which is how a palliative intervention matches without targeting the primary mechanism [S3, high].

## 19. Executable check
`validate_palliative(a)` refuses an instance with no declared burden or valued outcome, refuses one whose preference source is missing, and refuses to score it against mechanism reversal unless the person's utility includes it.

## 20. Falsifier
If people receiving a declared palliative intervention reported no reduction in the targeted burden and no improvement in the valued outcome, compared with those not receiving it, the intervention did not do what this class requires.

## 21. Competency questions
- Which burden or valued outcome is targeted, and whose values define it?
- Does the plan avoid importing a mechanism-reversal objective the person did not choose?

## 22. Axiom bindings
- A38 Goal plurality: comfort, length of life and function may conflict, and priorities must be declared.
- A51 Decision objective explicitness: the objective, benefits and harms of palliation are stated.
- A52 Value plurality: a single score is not value-neutral; the person's preferences govern.

## 23. Source register
- S1: World Health Organization, 2002, National cancer control programmes: policies and managerial guidelines, 2nd edition, Geneva: World Health Organization, ISBN 92 4 154557 7, definition of palliative care in the executive summary, pp. xv to xvi; verified 2026-12-18.
- S2: Temel JS et al., 2010, Early palliative care for patients with metastatic non-small-cell lung cancer, New England Journal of Medicine 363(8):733 to 742.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007 and P018.

## 24. Known gaps and limitations
The running haemorrhage exemplar does not fit well; the record says so and uses an oncology example. The RC-2.2 core, carried into RC-3.0 has no class for patient-reported outcome or quality of life; Utility BCSO:0267 and Preference BCSO:0271 carry it. The boundary with Supportive intervention depends on whether recovery is expected, which the definition implies but does not state.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
