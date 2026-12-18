---
id: BCSO:0425
label: Structural intervention
module: M09
parent: BCSO:0133
constraints: A16, A36, A57
predicates: none
links:
  - BCSOR:039 BCSO:0003 | the intervention targets components, removing, repairing, replacing or adding them
  - BCSOR:039 BCSO:0009 | the intervention targets topology, rerouting connections (bypass, shunt, embolization)
  - BCSOR:126 BCSO:0082 | counteracts: a structural intervention is chosen to remove or close the structural failure mechanism, such as a bleeding vessel or ruptured organ
  - BCSOR:117 BCSO:0419 | has quality: structural interventions carry an invasiveness grade
  - BCSOR:117 BCSO:0424 | has quality: structural interventions carry a reversibility grade, often low
---
# BCSO:0425 Structural intervention

## 1. Identity
ID BCSO:0425, label Structural intervention, module M09 Intervention & Treatment Logic, release parent BCSO:0133 Intervention.
Release definition (RC-3.0 draft, Tier 2): "An intervention that changes system structure or topology by removing, repairing, replacing, rerouting or adding components rather than modulating dynamics."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: an intervention whose effect is a change in what the system is made of or how it is connected. Parent Intervention fits. [authoring judgment]

## 3. Scope and distinctions
Instances by kind: removing (splenectomy for a shattered spleen), repairing (vessel suture), replacing (valve replacement), rerouting (coronary bypass, TIPS shunt) and adding (a stent, a pacemaker lead) [S2, moderate]. Angiographic embolization of a bleeding artery reroutes (closes) a vessel by a minimally invasive route [S2, moderate].
- Modulation BCSO:0525 and pharmacological interventions: change gain, threshold or set point without changing structure. Test: after the intervention is withdrawn, is the structure still changed?
- Function substitution BCSO:0403: replaces a function by an external device (ECMO, dialysis) without changing internal structure.
- Behavioral intervention BCSO:0412: acts through learning and decisions.
- Rollback BCSO:0298: a corrective intervention restoring a prior configuration; in a technical system it is often structural.
- Invasiveness BCSO:0419: the breach made to reach the target; a structural intervention can be minimally invasive.

## 4. Necessary conditions
- A target component or connection.
- A change of type removing, repairing, replacing, rerouting or adding.
- Persistence of the structural change after the procedure ends, independent of continued input.

## 5. Required attributes
- `target_component` or `target_connection`, `change_kind`, `approach` (open, endoscopic, percutaneous, endovascular), `invasiveness_grade`, `reversibility_grade`, `indication_ref`, `expected_structural_result`, `complications_monitored`.

## 6. Connections
- is_a Intervention BCSO:0133 (release parent, M09).
- targets (BCSOR:039) BCSO:0003 Component: the spleen, a vessel, a valve.
- targets (BCSOR:039) BCSO:0009 Topology: rerouted or closed connections.
- counteracts (BCSOR:126) BCSO:0082 Failure mechanism: the bleeding source is the maintained mechanism, and haemorrhage control is the matched action (P018).
- has quality (BCSOR:117) BCSO:0419 Invasiveness.
- has quality (BCSOR:117) BCSO:0424 Reversibility.

## 7. Domain profile bindings
In a procedure profile, instances bind to procedure codes (SNOMED CT procedure hierarchy, ICD-10-PCS root operations such as Resection, Repair, Replacement, Bypass, Occlusion), which encode the same change kinds [authoring judgment]. The neutral class carries no code.

## 8. Physiological exemplar
Haemorrhagic shock from abdominal trauma: resuscitation holds perfusion, but only a structural intervention (laparotomy with packing or splenectomy, or angiographic embolization) removes the bleeding source [S2, moderate]. Damage-control surgery limits the first operation to haemorrhage and contamination control, deferring reconstruction until physiology allows [S3, high]. Vasopressors cannot substitute for this: raising MAP without source control can increase bleeding, which is the basis of permissive hypotension before haemorrhage control [S2, moderate].

## 9. Failure and pathophysiology
Failures: delay of structural control while modulating dynamics (vasopressors and fluids in uncontrolled haemorrhage); incomplete removal or repair; complications of the breach (infection, injury to adjacent structures); irreversible loss of function (post-splenectomy infection risk); and a definitive operation in a patient too deranged to survive it, which damage control avoids [S2, moderate] [S3, high].

## 10. Observables and measurement
Imaging or direct confirmation of the structural result (vessel occluded on angiography, bleeding stopped at operation), physiological response (falling transfusion need, rising haemoglobin stability), and complications [S2, moderate].

## 11. Temporal behaviour
The change is made over minutes to hours and persists indefinitely unless reversed by another structural intervention; physiological consequences unfold over hours (haemostasis) to years (asplenia) [authoring judgment].

## 12. Clinical reasoning use
Question: is the problem maintained by a structural defect that only a structural change can remove, and has that change been made? Ignoring the class lets modulation be escalated against a structural cause; the why_needed draft (surgery and procedures structurally distinct from modulation) holds [S1, high].

## 13. Intervention and pharmacological evidence
Damage-control laparotomy for exsanguinating abdominal injury [Evidence: observational] [S3, high]. Surgical or angiographic haemorrhage control as the definitive treatment of haemorrhagic shock, with limited fluid until control [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
Architectural edits to a software or ML system: removing a faulty module, replacing a component, rewiring a data path, pruning a network or editing specific weights. The release note gives pruning, module replacement, rewiring and model editing [S1, high]. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
With the system as a graph G = (V, E) with component parameters θ, a structural intervention maps G → G′ by vertex removal or addition, edge removal or addition (rerouting), or vertex replacement (θ_v → θ_v′ with new type), so that the dynamics ẋ = f_G(x, u) change form, whereas modulation changes u or parameters within the same G [authoring judgment].

## 16. Parameters and ranges
- structural change kind | change_kind | one of remove, repair, replace, reroute, add | category | [authoring judgment]
- invasiveness grade | iota | profile-declared ordinal 0 to K | ordinal grade | [authoring judgment]

## 17. Computational realization
A `StructuralIntervention` with target, change kind, approach and the two quality grades. RT06 (event-sourced state store) records the structural change as a persistent change to the system model (the topology after the event differs); RT09 (assurance kernel) applies the authority and evidence thresholds for low-reversibility actions (A36); RT05 (semantic validator) refuses to treat continued modulation as definitive treatment when the maintained mechanism is structural. [authoring judgment]

## 18. Predicate roles
No predicate names this class, so none is bound. P018 MechanismMatched reads its BCSOR:126 link to the structural failure mechanism; P007 ActionAdmissible applies authority and safety terms raised by its invasiveness and low reversibility.

## 19. Executable check
`validate_structural(i)` refuses a structural intervention without target, change kind and approach; refuses one without invasiveness and reversibility grades; and refuses a plan that escalates modulation against a mechanism declared structural without a structural option or a recorded reason.

## 20. Falsifier
If, in haemorrhagic shock from a surgically accessible source, outcomes with escalating modulation alone matched outcomes with timely structural haemorrhage control, the distinction this record draws as a matter of clinical consequence would be unsupported.

## 21. Competency questions
- Is the maintained mechanism structural, and which component or connection must change?
- Which change kind and approach are chosen, at what invasiveness and reversibility?
- Has the structural result been confirmed?

## 22. Axiom bindings
- A16 Intervention rationale: the structural target and expected result are declared.
- A36 Reversibility awareness: low-reversibility structural changes need stronger evidence and authority.
- A57 Hazard primacy: the hazards of the breach and of irreversible loss are declared before a high-consequence procedure.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0425.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock and abdominal trauma chapters; edition and page to confirm.
- S3: Rotondo MF, Schwab CW, McGonigal MD et al., 1993, "Damage control": an approach for improved survival in exsanguinating penetrating abdominal injury, Journal of Trauma 35(3):375 to 382.

## 24. Known gaps and limitations
Release finding: the definition contrasts structure with "modulating dynamics", but some interventions do both (a stent changes structure and so flow dynamics; a drug that remodels tissue changes structure slowly); the class should be decided by the persistence test in field 3. Bridging structural interventions (damage control, REBOA) also fall under Bridging intervention BCSO:0413, whose parent is Supportive intervention. The ICD-10-PCS root-operation mapping is authoring judgment, not a checked profile.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
