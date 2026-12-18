---
id: BCSO:0358
label: Structural disruption injury
module: M06
parent: BCSO:0343
constraints: A02, A14, A32, A53
predicates: none
links:
  - BCSOR:024 BCSO:0342 | force beyond the deformation limit causes damage as loss of continuity (laceration, fracture, rupture)
  - BCSOR:019 BCSO:0062 | the stressor is mechanical, thermal or electrical energy transferred to the component
  - BCSOR:105 BCSO:0085 | triggered by: an impact, fall, penetration or blast starts the injury
  - BCSOR:027 BCSO:0284 | the extent of disruption for a given energy is moderated by fragility (osteoporotic bone, anticoagulated patient)
  - BCSOR:025 BCSO:0057 | disruption of vessels contributes to a resource deficit through haemorrhage
  - BCSOR:025 BCSO:0359 | crush and contusion contribute to unregulated destruction of the components caught in the zone of injury
  - BCSOR:105 BCSO:0759 | triggers: disrupted tissue and released contents trigger an inflammatory response
---
# BCSO:0358 Structural disruption injury

## 1. Identity
ID BCSO:0358, label Structural disruption injury, module M06 Dysfunction & Pathology, parent BCSO:0343 Injury (RC-3.0 draft addition, Tier 3).
Definition: "Injury caused by energy or force transfer that breaks component continuity or connections faster than they can deform reversibly."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process (energy transfer and the failure it produces), a subclass of Injury. Parent BCSO:0343 fits: a stressor (force) exceeds a tolerance (deformation limit) and produces damage (discontinuity). [authoring judgment]

## 3. Scope and distinctions
Instances: splenic or liver laceration from blunt abdominal trauma; stab wound to a femoral artery; long-bone fracture; aortic transection after deceleration; burn and electrical injury where thermal energy disrupts tissue.
- Resource-deprivation injury BCSO:0355: injury from supply falling below demand (ischaemia); the test is whether continuity was broken by energy transfer or tissue starved.
- Toxic injury BCSO:0356: injury from an agent's chemical interaction.
- Restoration injury BCSO:0344: injury from restoring a depleted flow.
- Unregulated component destruction BCSO:0359: the downstream fate of components caught in the zone; it can follow any injury type.
- Damage BCSO:0342: the persisting discontinuity, not the event.
Many real injuries combine types: crush (disruption) is followed by ischaemia (deprivation) and reperfusion (restoration injury).

## 4. Necessary conditions
- Transfer of mechanical, thermal or electrical energy to a component.
- Rate or magnitude beyond the component's reversible deformation limit. A force absorbed elastically is not injury.
- Loss of continuity or of connections (tear, fracture, rupture, coagulation of tissue).

## 5. Required attributes
- `energy_type` (blunt, penetrating, blast, thermal, electrical), `mechanism_description`, `bearer_refs[]`, `time_of_injury` (A02), `anatomical_extent` and severity score, `scale` (A53), `damage_refs[]`, `bleeding_present`.

## 6. Connections
- is_a BCSO:0343 Injury (release parent).
- causes (BCSOR:024) BCSO:0342 Damage: the causal model is mechanical failure under load beyond the material's limit.
- perturbed by (BCSOR:019) BCSO:0062 Stressor: the transferred energy.
- triggered by (BCSOR:105) BCSO:0085 Precipitating event: the impact or penetration.
- moderated by (BCSOR:027) BCSO:0284 Fragility: osteoporosis, coagulopathy and frailty change the injury produced by a given energy.
- contributes to (BCSOR:025) BCSO:0057 Resource deficit: vascular disruption leads to blood loss, the entry point of the haemorrhage exemplar.
- contributes to (BCSOR:025) BCSO:0359 Unregulated component destruction: crushed muscle undergoes necrosis.
- triggers (BCSOR:105) BCSO:0759 Inflammatory response.

## 7. Domain profile bindings
Clinical profiles bind anatomical injury descriptions to the Abbreviated Injury Scale and Injury Severity Score [S3, high]; ICD-10 chapter XIX (S00 to T98) codes specific injuries. These bind the injury instance, not the general class [authoring judgment].

## 8. Physiological exemplar
Blunt abdominal trauma lacerates the spleen; the disrupted vessels bleed, producing the haemorrhagic shock exemplar. ATLS grades the blood loss into classes: up to about 15% (class I) with little physiological change, through more than 40% (class IV) with marked hypotension [S1, moderate]. The structural injury is the starting point; the haemorrhage, hypoperfusion and compensation are downstream processes.

## 9. Failure and pathophysiology
The immediate failure is loss of continuity: haemorrhage from vessels, loss of load-bearing from fractures, loss of containment from hollow viscus rupture [S1, high]. Secondary injury follows from ischaemia, compartment syndrome, crush (muscle necrosis with hyperkalaemia and myoglobinuric kidney injury), infection, and the trauma-induced coagulopathy that worsens bleeding [S2, high] [S4, high]. Reasoning failure: anchoring on the visible injury and missing a concealed source of bleeding (pelvis, retroperitoneum, chest). [authoring judgment]

## 10. Observables and measurement
Mechanism of injury (history), physical examination, focused assessment with sonography for trauma, CT, and plain radiographs locate and grade the disruption [S1, high]. Severity is scored anatomically (AIS 1 to 6 per region; ISS as the sum of squares of the three highest regional AIS scores, range 0 to 75) [S3, high]. Haemodynamic consequences are measured separately (heart rate, blood pressure, lactate, base deficit).

## 11. Temporal behaviour
The disruption occurs in milliseconds; its consequences unfold over minutes (haemorrhage), hours (coagulopathy, compartment syndrome) and days (infection, multi-organ dysfunction). Most deaths from haemorrhage occur early, within the first hours after injury [S1, moderate] [S2, high].

## 12. Clinical reasoning use
Question: where has continuity been broken, and which breaks are causing ongoing loss? The primary survey (ABCDE) orders the search by threat to life, and haemorrhage control takes priority over definitive repair (damage-control surgery) [S1, high]. Ignoring the class means treating hypotension without finding the hole.

## 13. Intervention and pharmacological evidence
Mechanical control of bleeding (pressure, tourniquet, surgery, angioembolization) is the definitive treatment of haemorrhage from disruption [Evidence: guideline] [S1, high] [S2, high]. Tranexamic acid given within 3 hours of injury reduced death from bleeding in trauma patients with or at risk of significant haemorrhage [Evidence: RCT] [S5, high]. In the exemplar, vasopressors do not treat the disruption; European trauma guidance reserves them for life-threatening hypotension while volume is restored and bleeding controlled [Evidence: guideline] [S2, moderate].

## 14. Non-biological realization
A backhoe cutting a fibre trunk; a physical blow that cracks a storage device; a severed network partition. Energy transfer breaks a connection faster than any graceful degradation, and service loss follows downstream. Mapping kind: causal/mechanistic for physical infrastructure; TM0. [authoring judgment]

## 15. Mathematical representation
Load σ(t) on a component with reversible deformation limit σ_y and fracture limit σ_f. Injury occurs on the set {t : σ(t) > σ_f}, or when strain rate exceeds the rate at which the material can deform (viscoelastic: tolerance falls as rate rises). Continuity c ∈ {intact, broken} per connection; blood loss after vascular disruption is Q(t) = ∫ q(t) dt with q depending on vessel size and pressure. [authoring judgment]

## 16. Parameters and ranges
- blood loss in ATLS class IV haemorrhage | f_loss_classIV | above 40 | percent of blood volume | [S1, moderate]
- Injury Severity Score range | ISS | 0 to 75 | score | [S3, high]
- window for tranexamic acid benefit after injury | t_TXA | 3 or less | hours | [S5, high]

## 17. Computational realization
A `StructuralDisruptionInjury` record `{energy_type, mechanism, bearer_refs, time_of_injury, ais_by_region, iss, bleeding_sources[]}`. RT07 (reasoning engine) uses mechanism to raise can't-miss injury hypotheses; RT08 (planner) orders haemorrhage control before definitive repair; RT11 (monitor) tracks time since injury against the tranexamic acid window; RT05 (semantic validator) refuses an ISS computed from fewer than the three highest regions. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Structural disruption injury; it enters P002 to P004 only through the haemorrhage and compensation it sets in motion.

## 19. Executable check
`validate_structural_injury(i)` refuses an instance with no energy transfer recorded, refuses one with no loss of continuity, and refuses a "no injury" conclusion based on normal vital signs alone after a high-energy mechanism.

## 20. Falsifier
If tissue continuity were routinely broken without any energy transfer beyond the component's reversible limit (for example, spontaneous rupture of normal tissue), the class's causal model would be incomplete; such cases belong to fragility or degeneration and should not be filed here.

## 21. Competency questions
- Which components lost continuity, and which breaks cause ongoing loss?
- How severe is the anatomical injury, scored by a declared system?
- Is time since injury still inside the window for treatments that depend on it?

## 22. Axiom bindings
- A02 State-time binding: time of injury anchors every downstream window.
- A14 Causal-claim burden: the mechanism-to-injury link names the energy and its path.
- A32 Safety priority: haemorrhage control precedes definitive repair.
- A53 Scale binding: disruption is stated per component and region.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition; shock and haemorrhage chapter; edition and page to confirm.
- S2: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23(1):98.
- S3: Baker SP, O'Neill B, Haddon W and Long WB, 1974, The injury severity score: a method for describing patients with multiple injuries and evaluating emergency care, Journal of Trauma 14(3):187 to 196.
- S4: Bosch X, Poch E and Grau JM, 2009, Rhabdomyolysis and acute kidney injury, New England Journal of Medicine 361(1):62 to 72.
- S5: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2), Lancet 376(9734):23 to 32.

## 24. Known gaps and limitations
Release finding: the parent Injury BCSO:0343 links tolerance to BCSO:0076 Tolerance, which in RC-2.2 means pharmacological tolerance (reduced response to a repeated input); mechanical deformation limit is a different quality and has no class, so this record uses Fragility BCSO:0284 and Capacity-like prose instead. The definition's "faster than they can deform reversibly" fits mechanical rate-dependence but is awkward for thermal and electrical injury, which the why_needed implies. Haemorrhage itself has no class in the release; it is carried as a contribution to Resource deficit BCSO:0057. Wished relation: "loses continuity of" or a mereological "disconnects" between injury and connection BCSO:0007.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
