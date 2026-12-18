---
id: BCSO:0145
label: Contraindication
module: M09
parent: Information content entity
constraints: A18, A32, A12
predicates: P007
links:
  - BCSOR:098 BCSO:0288 | has hazard: a contraindication names the hazard the intervention would realize in that condition
  - BCSOR:018 BCSO:0272 | constrained by: whether expected harm exceeds tolerance is judged against a declared risk tolerance
  - BCSOR:056 BCSO:0176 | overridden by: a contraindication can be set aside only by an authorized override
  - BCSOR:031 BCSO:0109 | has provenance: the source of the contraindication (label, guideline, local policy) is recorded
  - BCSOR:032 BCSO:0104 | has uncertainty: whether the contraindicating condition is present may be uncertain
---
# BCSO:0145 Contraindication

## 1. Identity
ID BCSO:0145, label Contraindication, module M09 Intervention & Treatment Logic, RC-3.0 parent Information content entity.
RC-3.0 definition: "Condition under which an intervention is prohibited, discouraged, or requires exceptional justification because expected harm or invalidity exceeds tolerance."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared rule linking a condition to an intervention, with a strength (hard or relative). Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance links a condition to an intervention with a strength: permissive hypotension in a patient with severe traumatic brain injury (strong; cerebral perfusion needs a higher pressure); tranexamic acid more than 3 hours after injury; rate control of a compensatory sinus tachycardia in haemorrhage.
- Precondition BCSO:0144: must hold; a contraindication must not.
- Interaction BCSO:0146: one intervention or state changes another's effect. An interaction becomes a contraindication when its expected harm exceeds tolerance.
- Adverse effect BCSO:0149: a realized harm. A contraindication is a rule about expected harm before action.
- Hazard BCSO:0288: the harm source. The contraindication ties a hazard to a condition and an intervention.

## 4. Necessary conditions
- A named intervention and a named condition.
- Expected harm or invalidity under the condition exceeding a declared tolerance.
- A declared strength: hard (prohibited unless authorized exception) or relative (discouraged, needs justification).

## 5. Required attributes
- `intervention_ref`, `condition` (expression over state), `strength` (hard, relative), `hazard_ref`, `rationale`, `exception_rule_ref`, `source` with version, `evaluation` (TRUE, FALSE, UNKNOWN) with time.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has hazard (BCSOR:098) BCSO:0288 Hazard: secondary brain injury from low cerebral perfusion under permissive hypotension.
- constrained by (BCSOR:018) BCSO:0272 Risk tolerance: the profile's tolerance decides when expected harm counts as excessive.
- overridden by (BCSOR:056) BCSO:0176 Override: an authorized clinician can proceed with justification recorded.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: guideline edition, product information version.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: brain injury may not be confirmed before CT.
- Incoming: Intervention BCSO:0133 is contraindicated by it.

## 7. Domain profile bindings
Not warranted: the neutral class has no single clean code; specific contraindications are expressed in drug knowledge bases per product, not as one concept.

## 8. Physiological exemplar
In bleeding trauma patients without brain injury, a systolic pressure target of about 80 to 90 mmHg is recommended until bleeding is stopped, but in severe traumatic brain injury (GCS 8 or less) a mean arterial pressure of 80 mmHg or more is recommended instead, which makes permissive hypotension contraindicated in that condition [S1, moderate]. Beta-adrenergic and calcium channel blockers can significantly alter the haemodynamic response to haemorrhage [S2, high]; suppressing a compensatory tachycardia in a bleeding patient removes support for blood pressure and may precipitate collapse [authoring judgment].

## 9. Failure and pathophysiology
Contraindications fail when not checked, when the condition is unknown and read as absent, when a relative contraindication is treated as absolute (withholding a needed intervention) or the reverse. Alert fatigue from many low-value contraindication warnings leads to overrides of important ones. [authoring judgment]

## 10. Observables and measurement
The contraindicating condition is evaluated from declared observables: GCS and CT for brain injury, documented injury time, current medications [S1, moderate] [S2, high].

## 11. Temporal behaviour
Contraindications can appear (a CT showing brain injury) or lapse (bleeding controlled) during an episode; evaluation is time-indexed and repeated. [authoring judgment]

## 12. Clinical reasoning use
Question: is there any condition here under which this intervention would do more harm than tolerated? The error from ignoring the class is applying a protocol to a patient it was not built for, such as permissive hypotension in head injury. [authoring judgment]

## 13. Intervention and pharmacological evidence
Mean arterial pressure of 80 mmHg or more is recommended in severe traumatic brain injury with haemorrhage, instead of permissive hypotension [Evidence: guideline] [S1, moderate]. Tranexamic acid after 3 hours from injury was associated with increased bleeding death in an exploratory trial analysis [Evidence: RCT] [S3, moderate].

## 14. Non-biological realization
A rule that blocks a database migration while replication lag exceeds a threshold, or a policy forbidding a restart during an active backup. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A rule κ = (a, C, s, h) with condition C over state, strength s ∈ {hard, relative} and hazard h; active if C(x(t)) = TRUE. If s = hard and κ active, ActionAdmissible(a) = FALSE unless an authorized exception e applies. If C(x(t)) = UNKNOWN, the rule is treated as possibly active under A12.

## 16. Parameters and ranges
- mean arterial pressure target in severe brain injury with haemorrhage | MAP_TBI | 80 or more | mmHg | [S1, moderate]
- Glasgow Coma Scale defining severe brain injury for this rule | GCS_severe | 8 or less | score | [S1, moderate]

## 17. Computational realization
A `Contraindication` rule attached to an intervention type and evaluated per patient. RT09 (assurance kernel) evaluates the NOT HardContraindication conjunct of P007 and refuses action under an active hard contraindication unless an authorized override exists; relative contraindications require a recorded justification. RT06 (event-sourced state store) records evaluation and any override with actor and time (A26). [authoring judgment]

## 18. Predicate roles
- P007 ActionAdmissible(a, Z_t): this class supplies the NOT HardContraindication(a, Z_t) conjunct [S4, high]. P007's release source names BCSO:0133, BCSO:0174 and BCSO:0181, not this class; it is bound here because the conjunct reads it.
- P016 SafeAbstentionRequired applies when the contraindicating condition is UNKNOWN and no safe exception exists [S4, high].

## 19. Executable check
`evaluate_contraindication(k, state)` returns TRUE, FALSE or UNKNOWN. The admissibility check refuses an intervention under an active hard contraindication without an authorized override (A18), refuses to read an UNKNOWN condition as absent (A12), and refuses a relative contraindication override with no recorded justification.

## 20. Falsifier
If patients given an intervention despite a declared contraindication had no more of the named harm than comparable patients without the condition, the contraindication would be wrong.

## 21. Competency questions
- Is any condition present that blocks or raises the bar for this intervention?
- Is it hard or relative, and who may override it?
- Is the contraindicating condition known to be absent, or only not yet assessed?

## 22. Axiom bindings
- A18 Contraindication precedence: an active hard contraindication blocks the intervention unless an authorized exception applies.
- A32 Safety priority: prohibitions dominate performance goals.
- A12 Uncertainty explicitness: an unassessed condition is not treated as absent.

## 23. Source register
- S1: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 3 Shock (pp. 42 to 61); specific page not verified; verified 2026-12-18.
- S3: CRASH-2 collaborators, 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771):1096 to 1101.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007 and P016.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: P007 does not name this class in its source basis, though its HardContraindication term depends on it. The definition covers "prohibited, discouraged, or requires exceptional justification", three strengths; only "hard" is named by A18 and P007, so a profile must map the three strengths to hard and relative. BCSOR:092 has risk tolerance is typed from agents or policies, so BCSOR:018 constrained by is used instead to reach risk tolerance.
Source check 2026-12-18: ATLS (S2) states only that beta-blockers and calcium channel blockers alter the haemodynamic response to haemorrhage; the claim that suppressing tachycardia precipitates collapse is now authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
