---
id: BCSO:0032
label: Effector
module: M03
parent: Functional entity
constraints: A05, A06
predicates: none
links:
  - BCSOR:005 BCSO:0033 | realized in: an effector's function is realized in control actions
  - BCSOR:016 BCSO:0050 | draws on reserve: effectors draw on reserve capacity
  - BCSOR:018 BCSO:0072 | constrained by: effectors saturate
  - BCSOR:015 BCSO:0046 | consumes: effector action consumes resources
---
# BCSO:0032 Effector

## 1. Identity
ID BCSO:0032, label Effector, module M03 Regulation & Control, RC-3.0 parent Functional entity.
RC-3.0 definition: "An entity or process through which a selected control action changes system dynamics."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A functional entity defined by carrying action into the system. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Controller BCSO:0031: selects; the effector executes.
- Control action BCSO:0033: the occurrence; the effector is what performs it.
- Intervention BCSO:0133: an externally applied action; an effector is part of the system's own loop (though a clinician's infusion pump can act as one).

## 4. Necessary conditions
- Receives a selected control action.
- Changes system dynamics when it acts.

## 5. Required attributes
- `controller_ref`, `target_variable`, `range`, `saturation`, `latency`, `resource_use`.

## 6. Connections
- is_a Functional entity (release parent, upper level).
- realized in (BCSOR:005) BCSO:0033 Control action: arteriolar smooth muscle realizes vasoconstriction.
- draws on reserve (BCSOR:016) BCSO:0050 Reserve capacity: heart rate rise uses chronotropic reserve.
- constrained by (BCSOR:018) BCSO:0072 Saturation: maximal heart rate and maximal vasoconstriction.
- consumes (BCSOR:015) BCSO:0046 Resource: tachycardia raises myocardial oxygen consumption.

## 7. Domain profile bindings
Not warranted: Effector is a neutral role; specific tissues and receptors are coded in domain profiles.

## 8. Physiological exemplar
Baroreflex effectors in haemorrhage: sinoatrial node (heart rate), ventricular myocardium (contractility), arteriolar smooth muscle (resistance, especially in skin, gut and kidney), and venous smooth muscle (venoconstriction mobilizing blood from the venous reservoir), plus the adrenal medulla releasing adrenaline [S1, high].

## 9. Failure and pathophysiology
Effector failure or saturation ends compensation even with an intact controller: heart rate cannot exceed its maximum, and prolonged vasoconstriction produces ischaemia in the beds it shuts down [S1, high] [S2, moderate].

## 10. Observables and measurement
Heart rate (beats/min); peripheral vasoconstriction as delayed capillary refill (s) and cool, mottled skin; urine output fall as renal vasoconstriction (mL/kg/h) [S3, high].

## 11. Temporal behaviour
Heart rate responds within a beat or two; arteriolar tone within seconds; venous mobilization within tens of seconds; adrenal catecholamines within a minute [S1, moderate].

## 12. Clinical reasoning use
Effector signs (tachycardia, cool skin, oliguria) are the visible cost of compensation and appear before pressure falls; they are where compensated shock is detected [S3, high].

## 13. Intervention and pharmacological evidence
Beta blockers limit the heart-rate effector, masking tachycardia in haemorrhage [Evidence: expert consensus] [S3, high]. Vasopressors act on vascular effectors directly but do not correct volume loss [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Generator governors and fast-start units as frequency effectors; identity/reuse for the class. [authoring judgment]

## 15. Mathematical representation
An actuator map from control signal u to a change in dynamics, often first-order with gain K, time constant τ and saturation limits. [S4, high]

## 16. Parameters and ranges
- age-predicted maximal heart rate | HR_max | about 220 minus age (rough population estimate) | beats/min | [S5, low]
- normal capillary refill time | CRT | up to about 2 | s | [S3, moderate]

## 17. Computational realization
An `Effector` node with gain, latency, saturation and resource cost. RT08 uses effector limits when planning; RT05 links each effector's saturation to Reserve capacity, so P003 StrainedCompensation can see when effectors approach limits. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Effector as a source; effector saturation reaches P003 through Saturation BCSO:0072 and Reserve capacity BCSO:0050.

## 19. Executable check
`declare_effector(controller, target, limits)` refuses an effector with no controller, no target variable or no saturation limits.

## 20. Falsifier
If blocking the declared effector leaves the response to a perturbation unchanged, it was not the effector carrying that response.

## 21. Competency questions
- Which effectors are carrying compensation now?
- How close is each to its limit?

## 22. Axiom bindings
- A05 Action is not success: effector activity does not show regulation succeeded.
- A06 Reserve contextuality: effector reserve is defined against demand and horizon.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; nervous regulation of the circulation and circulatory shock (chapter/page not verified); verified 2026-12-18.
- S2: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11, 1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S4: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.
- S5: Tanaka H, Monahan KD and Seals DR, 2001, Age-predicted maximal heart rate revisited, Journal of the American College of Cardiology 37(1).

## 24. Known gaps and limitations
The 220 minus age rule is a crude population estimate; Tanaka and colleagues proposed 208 minus 0.7 × age, and individual spread is wide.
Source check 2026-12-18: Convertino et al. 2021 corrected from issue 11(1) to 11(2), pages 1531 to 1574, DOI added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
