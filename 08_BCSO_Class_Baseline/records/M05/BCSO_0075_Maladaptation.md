---
id: BCSO:0075
label: Maladaptation
module: M05
parent: BCSO:0064
constraints: A01, A14
predicates: none
links:
  - BCSOR:027 BCSO:0005 | moderated by: whether an adaptation is harmful depends on current conditions
  - BCSOR:022 BCSO:0069 | increases burden on: maladaptation adds cost without matching benefit
  - BCSOR:025 BCSO:0078 | contributes to: maladaptation contributes to dysfunction
---
# BCSO:0075 Maladaptation

## 1. Identity
ID BCSO:0075, label Maladaptation, module M05 Stress, Adaptation & Compensation, RC-3.0 parent BCSO:0064 Adaptation.
RC-3.0 definition: "Adaptation that becomes harmful, inefficient, destabilizing, or mismatched under current conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: an adaptation evaluated against current conditions and found harmful. RC-3.0 parents it to Adaptation BCSO:0064, which the definition already presupposes in "Adaptation that becomes harmful", so the harm is a further specification of an adaptation and not a separate process beside it. [authoring judgment]

## 3. Scope and distinctions
- Adaptation BCSO:0064: improves fit. Maladaptation is the same kind of structural change, now harmful or mismatched.
- Pathological process BCSO:0081: produces or propagates damage; maladaptation can become one, but it starts as a response that once helped.
- Compensation BCSO:0065: short-term, same structure; excessive compensation is harmful compensation, not maladaptation, unless it has changed structure.
- Strategic adaptation BCSO:0294: an adversary's adaptation; unrelated sense.

## 4. Necessary conditions
- An adaptation (BCSO:0064): a structural or parametric change that improved fit to the conditions it arose under.
- Current conditions under which that same adaptation is harmful, inefficient, destabilizing or mismatched (A01).

## 5. Required attributes
- `adaptation_ref`, `current_conditions_ref`, `harm_kind` (harmful, inefficient, destabilizing, mismatched), `evidence_refs[]`, `time`.

## 6. Connections
- is_a Adaptation BCSO:0064 (RC-3.0 parent): hypertrophy that once normalized wall stress and later drives failure is one adaptation under changed conditions, not a second process following the first.
- moderated by (BCSOR:027) BCSO:0005 Environment: the same adaptation is helpful or harmful depending on conditions.
- increases burden on (BCSOR:022) BCSO:0069 Adaptive burden: sustained neurohormonal activation adds cost.
- contributes to (BCSOR:025) BCSO:0078 Dysfunction: remodelling and pump failure.

## 7. Domain profile bindings
Not warranted: maladaptation is an evaluative process category; the conditions it produces carry their own codes.

## 8. Physiological exemplar
Cardiovascular, not haemorrhage: pressure-overload left ventricular hypertrophy first reduces wall stress, but sustained hypertrophy is associated with fibrosis, diastolic dysfunction and progression to heart failure [S1, moderate]. In heart failure, sustained sympathetic and renin-angiotensin activation, which supports output acutely, drives progressive remodelling: the neurohormonal hypothesis [S2, moderate].

## 9. Failure and pathophysiology
The adaptive response persists after its benefit is gone, or its cost exceeds its benefit under the new conditions; neurohormonal activation in chronic heart failure is the canonical case [S2, moderate].

## 10. Observables and measurement
Left ventricular mass index (g/m²) and wall thickness (mm) by echocardiography; plasma natriuretic peptides (pg/mL); serial ejection fraction (percent) [S3, high].

## 11. Temporal behaviour
Months to years; the change from adaptive to maladaptive is gradual and often detectable only in retrospect. [authoring judgment]

## 12. Clinical reasoning use
Question: is the response that once helped now doing harm? Ignoring it leads to supporting a response (for example, sympathetic drive in chronic heart failure) that should be blocked. In acute haemorrhage the same drive should be supported, not blocked: context decides (A01). [authoring judgment]

## 13. Intervention and pharmacological evidence
In heart failure with reduced ejection fraction, blocking maladaptive neurohormonal activation (beta blockers, renin-angiotensin system inhibitors or ARNI, mineralocorticoid antagonists) reduces mortality and hospitalization [Evidence: guideline] [S3, high].

## 14. Non-biological realization
An organization that keeps an emergency workaround as permanent process long after the emergency, at growing cost. Mapping kind: heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
An adaptation θ* = argmin over θ of L(θ; c_old) evaluated under current conditions c_new with L(θ*; c_new) > L(θ_0; c_new): the adapted parameters are worse than baseline for the present conditions. [authoring judgment]

## 16. Parameters and ranges
Not warranted: maladaptation thresholds depend on the specific adaptation and condition; no class-level range exists.

## 17. Computational realization
An evaluation of a recorded adaptation against current conditions, with evidence and a causal model reference (A14). RT05 flags it; RT08 uses the flag to prefer interventions that block the maladaptive mechanism. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names maladaptation; P018 MechanismMatched may take it as the hypothesis an intervention targets.

## 19. Executable check
`maladaptive(adaptation, conditions)` requires a recorded adaptation, current conditions and a harm kind with evidence. It refuses a maladaptation label without a named prior adaptation, and refuses one without stated current conditions (A01).

## 20. Falsifier
If blocking the proposed maladaptive mechanism did not improve outcomes under the current conditions, the response was not maladaptive there.

## 21. Competency questions
- Which earlier adaptation is now harmful, and under what conditions?
- Should the response be supported or blocked here?

## 22. Axiom bindings
- A01 Contextualized identity: harm is judged against declared current conditions and purpose.
- A14 Causal-claim burden: "becomes harmful" is a causal claim needing a model.

## 23. Source register
- S1: Frey N and Olson EN, 2003, Cardiac hypertrophy: the good, the bad, and the ugly, Annual Review of Physiology 65.
- S2: Packer M, 1992, The neurohormonal hypothesis: a theory to explain the mechanism of disease progression in heart failure, Journal of the American College of Cardiology 20(1).
- S3: Heidenreich PA et al., 2022, 2022 AHA/ACC/HFSA Guideline for the Management of Heart Failure: a report of the American College of Cardiology/American Heart Association Joint Committee on Clinical Practice Guidelines, Circulation 145(18):e895 to e1032, doi:10.1161/CIR.0000000000001063; verified 2026-12-18.

## 24. Known gaps and limitations
RC-3.0 C020 reparented this class to Adaptation (BCSO:0064), which the definition presupposes, so the record no longer carries a BCSOR:044 follows link to Adaptation as a stand-in for the subclass relation: a maladaptation does not follow an adaptation, it is one under changed conditions. Still no BCSOR relation expresses "becomes" (the change of standing over time), so the moment at which an adaptation turns maladaptive is held only in field 11 and the conditions reference. The haemorrhage exemplar does not exercise maladaptation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
