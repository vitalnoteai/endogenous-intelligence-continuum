---
id: BCSO:0343
label: Injury
module: M06
parent: BCSO:0081
constraints: A02, A14, A15, A53
predicates: none
links:
  - BCSOR:024 BCSO:0342 | an injury process produces damage in the component whose tolerance was exceeded
  - BCSOR:019 BCSO:0062 | an injury is driven by a stressor acting on the component (ischaemia, crush, toxin, heat)
  - BCSOR:018 BCSO:0076 | injury begins only when stress exceeds the component's tolerance
  - BCSOR:105 BCSO:0085 | triggered by: a precipitating event (vessel occlusion, impact, ingestion) starts the injury
  - BCSOR:026 BCSO:0082 | the step from stress to damage runs through a failure mechanism (ATP depletion, membrane rupture, calcium overload)
  - BCSOR:025 BCSO:0078 | injury contributes to dysfunction, directly and through the damage it leaves
  - BCSOR:071 BCSO:0227 | the damage produced is expressed after a latency (necrosis completes and biomarkers rise over hours)
---
# BCSO:0343 Injury

## 1. Identity
ID BCSO:0343, label Injury, module M06 Dysfunction & Pathology, release parent BCSO:0081 Pathological process, tier 1.
Release definition (RC-3.0 draft): "Pathological process in which a stressor exceeds a component's tolerance and produces damage."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process with three participants: a stressor, a component with a tolerance, and the damage that results. Parent Pathological process BCSO:0081 fits. "Injury" in clinical speech often names the resulting lesion ("a liver injury"); that lesion is Damage BCSO:0342 here. [authoring judgment]

## 3. Scope and distinctions
An instance names the stressor, the bearer component, its tolerance (as a magnitude and duration), the interval during which tolerance was exceeded, and the damage produced. Coronary occlusion causing myocyte necrosis, crush causing rhabdomyolysis, and hypoperfusion causing acute tubular necrosis in haemorrhagic shock are instances.
- Damage BCSO:0342: the persisting quality produced. Test: has it ended? An injury ends; damage can remain.
- Perturbation BCSO:0061 and Stressor BCSO:0062: a perturbation within tolerance is not injury. Test: was any damage produced?
- Stress response BCSO:0063: the system's reply to stress; may prevent injury.
- Pathological process BCSO:0081: the parent; progression, cascade and maladaptation are pathological processes that need not start with tolerance being exceeded.
- Restoration injury BCSO:0344: a subclass in which the stressor is the restoring of a depleted resource or flow.
- Error BCSO:0513: an agent's failed action; it may cause injury but is not one.

## 4. Necessary conditions
- A stressor acting on a named component.
- A declared tolerance for that component and stressor, as magnitude, duration or dose.
- Stress beyond tolerance during a time interval. Without exceedance, the event was a perturbation.
- Damage produced. If no damage results, the process was a stress, not an injury.

## 5. Required attributes
- `stressor_ref`, `bearer_ref`, `tolerance` (magnitude, duration, dose, with unit), `exceedance_interval` (start, end; A02), `damage_ref[]`, `mechanism_ref`, `scale` (A53), `causal_model_ref` and evidence for the stressor-damage link (A14).

## 6. Connections
- is_a BCSO:0081 Pathological process (release parent).
- causes (BCSOR:024) BCSO:0342 Damage: the process produces damage; the causal model is ischaemia-to-necrosis.
- perturbed by (BCSOR:019) BCSO:0062 Stressor: ischaemia, crush, heat, toxin.
- constrained by (BCSOR:018) BCSO:0076 Tolerance: no injury below tolerance.
- triggered by (BCSOR:105) BCSO:0085 Precipitating event: coronary occlusion, impact.
- mediated by (BCSOR:026) BCSO:0082 Failure mechanism: ATP depletion, ion-pump failure, calcium overload, membrane rupture.
- contributes to (BCSOR:025) BCSO:0078 Dysfunction.
- has latency (BCSOR:071) BCSO:0227 Latency: damage and its markers appear after a delay.
- Incoming: Restoration injury BCSO:0344 is a subclass; Damage BCSO:0342 follows it.

## 7. Domain profile bindings
Not warranted: injury is a domain-neutral process class; external codes (ICD injury chapters, SNOMED CT morphologic abnormalities) name specific injuries and lesions and belong in clinical domain profiles.

## 8. Physiological exemplar
Ischaemic myocyte injury: severe ischaemia stops oxidative phosphorylation, ATP falls, the sodium-potassium pump fails and cells swell; contractility stops within about a minute and this phase is reversible; irreversible injury, with membrane damage and mitochondrial calcium overload, follows after roughly 20 to 40 minutes [S1, high]. In haemorrhagic shock, the gut and kidney tolerate hypoperfusion for a limited time before tubular and mucosal injury begins [S1, high].

## 9. Failure and pathophysiology
Injury is itself a failure; its own failure modes are amplification (injured cells release mediators that injure neighbours) and second hits that land on tissue whose tolerance has fallen [S1, high]. Reasoning failures: attributing damage to the most recent stressor by temporal association alone (A15), and ignoring dose-duration: a short severe insult and a long moderate one can both exceed tolerance. [authoring judgment]

## 10. Observables and measurement
The process is inferred from its stressor (measured ischaemic time, pressure, temperature, drug level) and its product (biomarkers such as troponin in ng/L or creatine kinase in U/L, imaging, histology) [S1, high] [S2, high]. Injury time is usually estimated, not observed, and biomarker timing gives only a bracket. [authoring judgment]

## 11. Temporal behaviour
An injury has an onset (tolerance first exceeded), a reversible phase, a point of irreversibility, and an end (stressor removed) [S1, high]. Damage expression lags: troponin rises over hours after myocardial injury and remains elevated for days [S2, high].

## 12. Clinical reasoning use
Question: is tolerance being exceeded now, and how long until damage becomes irreversible? This sets urgency (door-to-balloon time, time to haemorrhage control). Ignoring the class leads to treating the marker after the window for preventing damage has closed. [authoring judgment]

## 13. Intervention and pharmacological evidence
Prompt reperfusion limits ischaemic injury: primary PCI within guideline time targets in ST-elevation myocardial infarction reduces infarct size and mortality [Evidence: guideline] [S3, high]. Removing or shortening the stressor (haemorrhage control, cooling in heat stroke) is the general principle; pharmacological cardioprotection added to reperfusion has not yet shown consistent clinical benefit [Evidence: RCT] [S4, moderate].

## 14. Non-biological realization
A power surge exceeding a component's rating and burning out a capacitor; a corrupt input that crashes a process and leaves a corrupted file; a load spike that exceeds a disk's write endurance. Each is a stressor beyond tolerance producing a persistent defect [authoring judgment]. Mapping kind: causal/mechanistic for electrical overstress (rating, exceedance, damage); TM0 until validated in a target profile.

## 15. Mathematical representation
Let s(t) be stress, τ the tolerance and D the damage fraction (BCSO:0342). Injury is the set of intervals I = {t : s(t) > τ(t)}, nonempty. A dose-threshold damage model is dD/dt = k · max(0, s(t) − τ(t))^n · (1 − D), so D(t_end) = 1 − exp(−k ∫_I (s − τ)^n dt) for constant τ. With n = 0 this reduces to a duration threshold (damage begins after a tolerance time), the form used for ischaemic time; with n = 1 it is a stress-time product, the form used in cumulative-damage (Miner's rule) fatigue models in engineering. [authoring judgment]

## 16. Parameters and ranges
- tolerance time of myocytes to severe ischaemia before irreversible injury | τ_t | about 20 to 40 | min | [S1, high]
- reversible phase marker, loss of contractility | t_rev | about 1 | min | [S1, high]
- door-to-balloon target for primary PCI | t_DTB | 90 or less | min | [S3, high]
- damage accrual exponent | n | 0 (duration threshold) to 1 (stress-time product) | dimensionless | [authoring judgment]

## 17. Computational realization
An `Injury` process record `{stressor_ref, bearer_ref, tolerance, exceedance_interval, damage_refs[], mechanism_ref, causal_model_ref, evidence[]}`. RT11 (monitor) integrates exceedance time against tolerance for declared stressors (ischaemic time, hypotension time) and raises an obligation before the irreversibility point. RT05 (semantic validator) refuses an injury with no tolerance or no damage, and refuses a causal stressor-to-damage link resting only on temporal sequence (A15). RT06 (event-sourced state store) records the exceedance interval so later damage can be attributed. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Injury in its source basis; injury enters P004 Decompensated and P009 Recovered only through the damage and dysfunction it produces.

## 19. Executable check
`validate_injury(i)` refuses an injury with no declared tolerance, with an exceedance interval of zero length, with no damage produced, or with a stressor-damage link whose only support is temporal order. It returns UNKNOWN when tolerance is undeclared rather than assuming it was exceeded.

## 20. Falsifier
If damage of the declared kind appeared in the component without the stressor ever exceeding the declared tolerance, or stress repeatedly exceeded tolerance without any damage, either the tolerance was misdeclared or the process is not injury by this stressor.

## 21. Competency questions
- Which stressor exceeded which component's tolerance, and for how long?
- Is the injury still in its reversible phase?
- Is the observed damage attributable to this injury under the declared causal model?

## 22. Axiom bindings
- A02 State-time binding: the exceedance interval is time-indexed.
- A14 Causal-claim burden: the stressor-to-damage link names its causal model.
- A15 Association non-equivalence: a stressor preceding damage is not enough.
- A53 Scale binding: tolerance and damage are stated at a scale (cell, tissue, organ).

## 23. Source register
- S1: Kumar V, Abbas AK and Aster JC, 2020, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier; chapter on cell injury, cell death and adaptations; edition and page to confirm.
- S2: Thygesen K, Alpert JS, Jaffe AS et al., 2018, Fourth Universal Definition of Myocardial Infarction (2018), Circulation 138(20):e618 to e651.
- S3: O'Gara PT, Kushner FG, Ascheim DD et al., 2013, 2013 ACCF/AHA guideline for the management of ST-elevation myocardial infarction, Circulation 127(4):e362 to e425, doi:10.1161/CIR.0b013e3182742cf6.
- S4: Hausenloy DJ, Kharbanda RK, Møller UK et al., 2019, Effect of remote ischaemic conditioning on clinical outcomes in patients with acute myocardial infarction (CONDI-2/ERIC-PPCI), Lancet 394(10207):1415 to 1424.

## 24. Known gaps and limitations
Release finding: the definition makes damage a necessary product, so a stressor that exceeds tolerance and is reversed before any persistent alteration is not an injury; clinical language ("reversible injury") disagrees, and profiles must map reversible cell injury to Stress response BCSO:0063 or Dysfunction BCSO:0078. Tolerance BCSO:0076 is a system quality in RC-2.2; component-level tolerance per stressor is needed here and is not expressed. A relation "exceeds" (stress exceeds tolerance) would be more precise than BCSOR:018 constrained by.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
