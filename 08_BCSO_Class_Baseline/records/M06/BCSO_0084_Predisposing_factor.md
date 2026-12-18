---
id: BCSO:0084
label: Predisposing factor
module: M06
parent: BCSO:0173
constraints: A15, A45, A48
predicates: none
links:
  - BCSOR:025 BCSO:0078 | contributes to: a predisposing factor raises the probability of dysfunction without being sufficient
  - BCSOR:064 BCSO:0257 | maps to: in a causal model a predisposing factor often plays the role of an effect modifier
  - BCSOR:025 BCSO:0129 | contributes to: a predisposing factor raises the risk of dysfunction
---
# BCSO:0084 Predisposing factor

## 1. Identity
ID BCSO:0084, label Predisposing factor, module M06 Dysfunction & Pathology, RC-3.0 parent Role BCSO:0173.
RC-3.0 definition: "A factor that changes susceptibility or probability of dysfunction without necessarily being sufficient to cause it."
Development record. RC-3.0 definition controls.

## 2. Ontological category
A role (a specifically dependent continuant), as the RC-3.0 parent Role BCSO:0173 declares: the status is held relative to a named dysfunction and population, and the same item is predisposing for one dysfunction and irrelevant to another. The bearer, such as the anticoagulant therapy or the patient's age, is attached to the role by bears role (BCSOR:110). [authoring judgment]

## 3. Scope and distinctions
An instance names the factor, the dysfunction whose susceptibility or probability it changes, the direction, and the population. Anticoagulant therapy increases the severity and probability of haemorrhage after injury; beta blockade blunts the heart rate response to blood loss; older age lowers physiological reserve.
- Etiologic factor BCSO:0083: contributes to initiation. A predisposing factor need not start anything.
- Precipitating event BCSO:0085: the trigger in a susceptible system; a predisposing factor sets the susceptibility.
- Maintaining factor BCSO:0086: acts after initiation to sustain.
- Risk BCSO:0129: the probability itself; the predisposing factor is what changes it.

## 4. Necessary conditions
- A named factor and a named dysfunction.
- A change in susceptibility or probability in a declared population or regime (A45).
- Not, by itself, declared sufficient.

## 5. Required attributes
- `factor_ref`, `dysfunction_ref`, `direction` (raises or lowers), `effect_measure` with uncertainty, `population_ref`, `causal_model_ref` where causal language is used.

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent, M11); the bearer of the role is attached to it by bears role (BCSOR:110) rather than by is_a. No link is written for that here because the bearer is whatever item the case names, not a fixed BCSO class.
- contributes to (BCSOR:025) BCSO:0078 Dysfunction: anticoagulation contributes to the severity of post-traumatic bleeding without causing it.
- maps to (BCSOR:064) BCSO:0257 Effect modifier: mapping kind structural; the factor changes the effect of the etiologic exposure.
- contributes to (BCSOR:025) BCSO:0129 Risk: the factor raises the probability of the dysfunction.
- Incoming: Compensatory capacity BCSO:0067, Etiologic factor BCSO:0083 and Precipitating event BCSO:0085 are moderated by it.

## 7. Domain profile bindings
Not warranted: predisposing factors are coded by their own kind (drug, age, comorbidity), not as a class.

## 8. Physiological exemplar
In haemorrhage, predisposing factors change both the bleeding and the response to it: anticoagulants and antiplatelet agents worsen bleeding; beta blockers and pacemakers limit the tachycardic response; older patients have less cardiac reserve, so the usual vital-sign responses may be absent [S1, high] [S2, high].

## 9. Failure and pathophysiology
Reasoning failures: reading a normal heart rate as no blood loss in a beta-blocked patient [S1, high]; treating a predisposing factor as the cause (A15); applying a factor's effect estimated in one population to another without justification (A45). [authoring judgment]

## 10. Observables and measurement
Medication history and reconciliation, age, comorbidities; laboratory tests of anticoagulant effect (INR, anti-Xa activity, viscoelastic tests) [S2, high].

## 11. Temporal behaviour
Usually present before and throughout the episode; some are modifiable in minutes (anticoagulant reversal), others are fixed (age). [authoring judgment]

## 12. Clinical reasoning use
Question: what makes this system more or less susceptible, and does it change how manifestations should be read? Ignoring it gives false reassurance from blunted vital signs and delays reversal of anticoagulation [S1, high] [S2, high].

## 13. Intervention and pharmacological evidence
Reverse modifiable predisposing factors in bleeding patients: prothrombin complex concentrate and vitamin K for vitamin K antagonists, idarucizumab for dabigatran, specific reversal agents or concentrates for factor Xa inhibitors [Evidence: guideline] [S2, high].

## 14. Non-biological realization
An unpatched library version that does not cause an outage but makes an exploit or load spike far more likely to cause one. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Z is predisposing for dysfunction D in population Π if P(D | Z = z1, E) ≠ P(D | Z = z0, E) for relevant exposures E, and Z alone is not a sufficient cause. As an effect modifier, the effect of E on D differs across strata of Z.

## 16. Parameters and ranges
Not warranted: effect measures are specific to each factor, dysfunction and population pair.

## 17. Computational realization
A `PredisposingFactor` role binding with direction, effect measure and population. RT07 uses it to adjust priors and the expected manifestation pattern; RT05 flags a vital-sign rule as unreliable when a blunting factor is declared, so the rule returns UNKNOWN instead of normal (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes susceptibility modifiers as input; they act through profile parameters.

## 19. Executable check
A validator refuses a predisposing factor with no population, refuses a predisposing factor declared as sufficient cause, and refuses a heart-rate-based reassurance rule when a declared factor blunts heart rate response.

## 20. Falsifier
If, in the declared population, the probability or severity of the dysfunction is the same with and without the factor after adequate adjustment, it is not predisposing there.

## 21. Competency questions
- What changes this patient's susceptibility to this dysfunction?
- Does any factor make the usual manifestations unreliable?
- Which factors can be reversed now?

## 22. Axiom bindings
- A15 Association non-equivalence: an association with dysfunction does not make a factor causal.
- A45 Reference contextuality: the effect of a factor holds for a declared population.
- A48 Causal role contextuality: predisposing and effect-modifier roles are relative to a declared question.

## 23. Source register
- S1: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter and geriatric trauma chapter (chapter/page not verified); verified 2026-12-18.
- S2: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.

## 24. Known gaps and limitations
Predisposing factors act both on the dysfunction (more bleeding) and on manifestation and compensation (blunted heart rate); no relation reads "changes susceptibility to", so contributes to and moderated by still carry it. RC-3.0 C030 reparented this class and Etiologic factor BCSO:0083 to Role BCSO:0173, so the two no longer carry different disjunctive parents for no stated reason. One gap the change leaves: several predisposing factors are qualities (age), while the domain of bears role (BCSOR:110) is "entity, process, or variable", so attaching a quality bearer to the role is not covered by the relation as written. [authoring judgment]

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
