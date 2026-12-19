---
id: BCSO:0062
label: Stressor
module: M05
parent: BCSO:0173
constraints: A14, A58
predicates: none
links:
  - BCSOR:003 BCSO:0061 | participates in: a stressor is what carries a perturbation into the system
  - BCSOR:025 BCSO:0052 | contributes to: a stressor raises regulatory demand
  - BCSOR:022 BCSO:0069 | increases burden on: a stressor adds to adaptive burden
  - BCSOR:025 BCSO:0129 | contributes to: a stressor raises the risk of damage or failure
---
# BCSO:0062 Stressor

## 1. Identity
ID BCSO:0062, label Stressor, module M05 Stress, Adaptation & Compensation, RC-3.0 parent BCSO:0173 Role.
RC-3.0 definition: "A perturbing influence capable of increasing regulatory demand, burden, damage, or risk."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role: the same thing (cold, a toxin, an open wound with bleeding) is a stressor only relative to a system whose demand, burden, damage or risk it can raise. RC-3.0 parents it to Role BCSO:0173; the entity or process that holds the role is attached as its bearer by bears role (BCSOR:110). [authoring judgment]

## 3. Scope and distinctions
- Perturbation BCSO:0061: any change that can alter trajectory. The stressor is what carries such a change into the system, and holds the role only where the change can raise demand, burden, damage or risk; what carries a perturbation that only shifts the operating point harmlessly is not a stressor.
- Etiologic factor BCSO:0083: initiates a pathological process. A stressor need not cause disease; most are absorbed by regulation.
- Hazard BCSO:0288: a source of potential harm in a safety analysis; a stressor is defined by its effect on regulatory demand.
- Threat actor BCSO:0291: a strategic stressor that adapts (A58).

## 4. Necessary conditions
- An influence on a declared system.
- A bearer: the entity or process that holds the role in that context (BCSOR:110). The role is not a kind the bearer belongs to, so the same item is a stressor here and not there.
- A demonstrated or modelled capacity to increase at least one of regulatory demand, burden, damage or risk (A14).

## 5. Required attributes
- `system_ref`, `bearer_ref`, `kind` (physical, chemical, biological, psychological, informational), `intensity` with unit, `exposure_window`, `effect_path` (demand, burden, damage, risk), `strategic` (boolean).

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent): stressor is a status held relative to a system, with the bearer attached by bears role (BCSOR:110); no bearer class is named here because any entity or process can hold it.
- participates in (BCSOR:003) BCSO:0061 Perturbation: the bleeding wound carries the volume-loss perturbation.
- contributes to (BCSOR:025) BCSO:0052 Demand: volume loss raises the demand on baroreflex, renin-angiotensin and vasopressin systems.
- increases burden on (BCSOR:022) BCSO:0069 Adaptive burden: sustained vasoconstriction and tachycardia carry tissue and metabolic cost.
- contributes to (BCSOR:025) BCSO:0129 Risk: risk of decompensation and organ injury.
- Incoming: Stress response BCSO:0063 responds to it.

## 7. Domain profile bindings
Not warranted: stressor is a relational role over many domains, and no single external code captures it.

## 8. Physiological exemplar
Haemorrhage is the stressor. In conscious mammals the first, compensatory phase is baroreflex sympathetic vasoconstriction, apparently augmented by renin release; adrenal catecholamine and vasopressin release contribute little at first and rise mainly in a second phase that begins after about 30 percent loss of blood volume [S1, moderate]. Cortisol and catecholamines are the principal mediators of the general stress response [S4, moderate]. Selye's original observation was that diverse noxious agents produce a common, nonspecific response pattern [S2, moderate].

## 9. Failure and pathophysiology
A stressor fails the system when demand outruns compensatory capacity, or when the response itself causes harm (sustained splanchnic and renal vasoconstriction in haemorrhage) [authoring judgment]. Reasoning fails when one stressor is tracked and a second (hypothermia, acidosis) is missed; ATLS treats these as compounding [S3, high].

## 10. Observables and measurement
The stressor itself is measured in its own terms (estimated blood loss in mL, temperature in degrees C); its effect is read from the stress response (heart rate, catecholamines, cortisol) [S1, moderate].

## 11. Temporal behaviour
Acute (minutes to hours, haemorrhage), repeated (intermittent), or chronic (months). Chronicity changes the cost: repeated or sustained exposure is what accumulates allostatic load [S4, moderate].

## 12. Clinical reasoning use
Question: what is driving demand, and is it still acting? Treating the response (tachycardia) without naming the stressor (ongoing bleeding) is the classic error. [authoring judgment]

## 13. Intervention and pharmacological evidence
Remove or limit the stressor first: haemorrhage control and prevention of hypothermia are standard trauma priorities [Evidence: guideline] [S3, high].

## 14. Non-biological realization
A sustained traffic surge on a web service, heat stress on a transformer. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A disturbance d(t) with a declared effect map d → ΔD (demand), ΔB (burden), or Δr (risk); stressor iff at least one is positive under the model. [authoring judgment]

## 16. Parameters and ranges
Not warranted: stressor intensity has no class-level range; units depend entirely on the stressor kind.

## 17. Computational realization
A `Stressor` role assertion binding a bearer (entity or process) to the system, the perturbation it carries and the demand it raises. RT05 uses it to attribute rising demand to a cause; RT11 keeps an obligation open while an active stressor is unaddressed. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a stressor directly; it acts through demand, burden and deficit terms.

## 19. Executable check
`stressor(s)` requires a system, an effect path, and an exposure window. It refuses a stressor with no declared effect path, because without one it is only a perturbation (A14).

## 20. Falsifier
If removing a declared stressor produced no fall in regulatory demand or burden, it was not a stressor for this system.

## 21. Competency questions
- What is raising demand on this system, and is it still acting?
- Are several stressors compounding?

## 22. Axiom bindings
- A14 Causal-claim burden: "capable of increasing demand" is a causal claim that needs a stated model.
- A58 Adversarial distinction: strategic stressors are modelled separately from random ones.

## 23. Source register
- S1: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305; verified 2026-12-18.
- S2: Selye H, 1936, A syndrome produced by diverse nocuous agents, Nature 138:32.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S4: McEwen BS, 1998, Protective and damaging effects of stress mediators, New England Journal of Medicine 338(3).

## 24. Known gaps and limitations
Source check 2026-12-18: S1 (Schadt and Ludbrook 1991) places adrenal catecholamine and vasopressin release mainly in phase II, not in a graded rise with loss; field 8 corrected, cortisol re-cited to S4, and the harm clause in field 9 marked authoring judgment.
RC-3.0 C030 reparented this class to Role (BCSO:0173), borne by an entity or process relative to a declared system, which is what this record asked for; the union parent "Entity or process" is gone. "Capable of" makes membership dispositional and model-dependent.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
