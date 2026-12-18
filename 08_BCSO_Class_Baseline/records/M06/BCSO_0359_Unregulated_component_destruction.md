---
id: BCSO:0359
label: Unregulated component destruction
module: M06
parent: BCSO:0343
constraints: A02, A09, A14, A36
predicates: none
links:
  - BCSOR:105 BCSO:0355 | triggered by: ischaemia beyond reserve is the commonest route to uncontrolled cell death
  - BCSOR:024 BCSO:0342 | the component is destroyed, the extreme and irreversible form of damage
  - BCSOR:024 BCSO:0753 | membrane rupture releases damage-associated signals (HMGB1, ATP, uric acid) into the surroundings
  - BCSOR:105 BCSO:0759 | triggers: the released contents trigger an inflammatory response
  - BCSOR:025 BCSO:0091 | released contents injure distant components and contribute to a cascade (hyperkalaemia, myoglobin kidney injury)
  - BCSOR:028 BCSO:0095 | manifests as: intracellular proteins appearing in blood (creatine kinase, troponin, lactate dehydrogenase)
  - BCSOR:105 BCSO:0770 | triggers: debris left by destroyed components triggers clearance
---
# BCSO:0359 Unregulated component destruction

## 1. Identity
ID BCSO:0359, label Unregulated component destruction, module M06 Dysfunction & Pathology, parent BCSO:0343 Injury (RC-3.0 draft addition, Tier 3).
Definition: "Uncontrolled breakdown of a component that releases its contents and damage signals into its surroundings."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process: the breakdown of a component. The parent Injury BCSO:0343 fits awkwardly: injury is the stressor-exceeds-tolerance process, while this class is a fate that follows many injuries (ischaemic, toxic, mechanical). It reads better as a pathological process caused by injury (field 24). [authoring judgment]

## 3. Scope and distinctions
Instances: coagulative necrosis of myocardium after coronary occlusion; acute tubular necrosis in prolonged haemorrhagic shock; rhabdomyolysis after crush; liquefactive necrosis in brain infarction; caseous necrosis in tuberculosis.
- Regulated component elimination BCSO:0735 (apoptosis and related programs): controlled, contents packaged, little inflammation. The test is whether membrane integrity was lost with release of contents. Necroptosis and pyroptosis are regulated programs with a lytic, necrosis-like outcome; they sit between the two and need an explicit decision (field 24).
- Injury BCSO:0343 and its subclasses: the process that exceeded tolerance; destruction is what can follow.
- Damage BCSO:0342: a persisting alteration; destruction removes the component.
- Replicative senescence BCSO:0357: the component survives.

## 4. Necessary conditions
- Loss of the component's integrity (membrane rupture) without a controlled program limiting it.
- Release of contents into the surroundings.
- Irreversibility: the component does not recover. Reversible swelling is injury, not destruction.

## 5. Required attributes
- `component_ref`, `tissue` and `scale`, `cause_ref` (injury type), `onset` and `extent` (A02), `released_markers[]` with values, `morphology` (coagulative, liquefactive, caseous), `systemic_effects[]`.

## 6. Connections
- is_a BCSO:0343 Injury (release parent).
- triggered by (BCSOR:105) BCSO:0355 Resource-deprivation injury: ischaemic necrosis.
- causes (BCSOR:024) BCSO:0342 Damage: complete loss of the component.
- causes (BCSOR:024) BCSO:0753 Damage-associated signal: necrotic cells release HMGB1 and other signals; the causal model is membrane rupture.
- triggers (BCSOR:105) BCSO:0759 Inflammatory response.
- contributes to (BCSOR:025) BCSO:0091 Cascade: potassium, myoglobin and proteases released into the circulation injure other organs.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: enzymes and structural proteins rise in blood.
- triggers (BCSOR:105) BCSO:0770 Debris clearance.

## 7. Domain profile bindings
Not warranted: necrosis is coded by organ-specific diagnoses and morphology codes (SNOMED CT morphologic abnormality hierarchy), not by one general concept that matches this domain-neutral class.

## 8. Physiological exemplar
In haemorrhagic shock prolonged hypoperfusion produces acute tubular necrosis in the kidney and mucosal necrosis in the gut; in crush injury, necrotic muscle releases potassium and myoglobin, causing hyperkalaemia and acute kidney injury [S1, high] [S2, high]. Rhabdomyolysis is usually recognized by a creatine kinase rise to at least five times the upper limit of normal [S2, moderate]. Myocardial necrosis releases cardiac troponin, the basis of the definition of myocardial infarction [S3, high].

## 9. Failure and pathophysiology
Necrosis is the failure mode that spreads harm: released contents are toxic or inflammatory, recruiting neutrophils that cause further damage, and systemic release drives distant organ injury [S1, high] [S4, high]. Necrotic cells release HMGB1, which triggers inflammation, whereas apoptotic cells retain it [S4, high]. Reasoning failure: treating rising markers as ongoing injury when they reflect release from destruction that is already complete (A09). [authoring judgment]

## 10. Observables and measurement
Circulating markers (troponin in ng/L, creatine kinase in U/L, lactate dehydrogenase, potassium in mmol/L, myoglobin), imaging (late gadolinium enhancement, CT hypoattenuation) and histology (loss of nuclei, eosinophilia, inflammatory infiltrate) [S1, high] [S3, high]. Markers bracket the timing but lag the event.

## 11. Temporal behaviour
Irreversibility in myocardium follows roughly 20 to 40 minutes of severe ischaemia; histological changes appear over hours and inflammatory infiltration over 1 to 3 days [S1, high]. Creatine kinase peaks within about 1 to 3 days after muscle injury [S2, moderate]. Troponin rises within hours and stays elevated for days [S3, high].

## 12. Clinical reasoning use
Questions: how much tissue has been destroyed, and what has its release set in motion? The amount of necrosis sets prognosis (infarct size), and its release products set urgent tasks (treat hyperkalaemia, protect kidneys in rhabdomyolysis). Ignoring it misses the systemic phase of a local injury [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
In rhabdomyolysis, early aggressive fluid resuscitation to maintain urine output is recommended to prevent kidney injury; evidence for bicarbonate or mannitol is weak [Evidence: expert consensus] [S2, moderate]. Hyperkalaemia from cell destruction is treated with calcium for membrane stabilization and insulin with glucose to shift potassium [Evidence: guideline] [S2, moderate]. Limiting the extent depends on removing the cause early (reperfusion, haemorrhage control) rather than on any agent acting on necrosis itself [authoring judgment].

## 14. Non-biological realization
A process crash that dumps corrupted memory into shared storage, or a disk failure that spills partial writes into a replicated store, so neighbours read garbage and fail in turn. Contrast with a graceful shutdown that flushes and releases resources (regulated elimination). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Let N be the number of viable components and n_d the destroyed count. Released marker mass M = m_c · n_d with per-component content m_c; plasma concentration C(t) follows a one-compartment model dC/dt = R(t)/V − k_el·C, so peak C reflects the release rate R(t) and clearance, not the destruction rate alone. Collateral effect: dn_d,neighbours/dt = β·M(t), which gives the cascade term. [authoring judgment]

## 16. Parameters and ranges
- time to irreversible injury in severely ischaemic myocardium | τ_irrev_myo | about 20 to 40 | min | [S1, high]
- creatine kinase threshold commonly used for rhabdomyolysis | CK_rhabdo | 5 or more | multiples of upper limit of normal | [S2, moderate]
- 99th-percentile upper reference limit as cardiac troponin decision limit | cTn_URL99 | assay-specific | ng/L | [S3, high]

## 17. Computational realization
A `ComponentDestruction` record `{component_ref, cause_ref, onset, extent, markers[], morphology, systemic_effects[]}`. RT11 (monitor) tracks release markers and systemic consequences (potassium, creatinine); RT07 (reasoning engine) distinguishes ongoing destruction from completed release by marker trajectory; RT05 (semantic validator) refuses an instance labelled unregulated that carries evidence of an intact apoptotic program without membrane rupture. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Unregulated component destruction; its effects reach P004 Decompensated only through the dysfunction and cascades it produces.

## 19. Executable check
`validate_unregulated_destruction(x)` refuses an instance with no evidence of release of contents, refuses one where the component recovered, and refuses an inference of ongoing destruction from a single elevated marker value without trajectory.

## 20. Falsifier
If necrotic cell death released no damage signals and evoked no inflammatory response in a setting with intact defense, the definition's release clause and the triggering link would both be wrong.

## 21. Competency questions
- Was the component destroyed with release of contents, or eliminated by a regulated program?
- How much tissue was destroyed, judged from markers and imaging with their lag?
- Which systemic consequences of the release must be treated now?

## 22. Axiom bindings
- A02 State-time binding: onset, marker peaks and systemic effects are time indexed.
- A09 Many-to-many manifestation: one marker can arise from several destroyed tissues and one destruction produces several markers.
- A14 Causal-claim burden: causal links to damage signals and cascades name their mechanism.
- A36 Reversibility awareness: destruction is irreversible by definition.

## 23. Source register
- S1: Kumar V, Abbas AK and Aster JC, 2020, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier; chapter on cell injury and cell death; edition and page to confirm.
- S2: Bosch X, Poch E and Grau JM, 2009, Rhabdomyolysis and acute kidney injury, New England Journal of Medicine 361(1):62 to 72.
- S3: Thygesen K et al., 2018, Fourth Universal Definition of Myocardial Infarction (2018), Circulation 138(20):e618 to e651.
- S4: Scaffidi P, Misteli T and Bianchi ME, 2002, Release of chromatin protein HMGB1 by necrotic cells triggers inflammation, Nature 418(6894):191 to 195.
- S5: Galluzzi L et al., 2018, Molecular mechanisms of cell death: recommendations of the Nomenclature Committee on Cell Death 2018, Cell Death and Differentiation 25(3):486 to 541.

## 24. Known gaps and limitations
Release finding: the parent Injury BCSO:0343 is the tolerance-exceedance process, while this class is an outcome of injury; necrosis can follow ischaemic, toxic or mechanical injury, so is_a Injury makes it a sibling of its own causes. A parent of Pathological process BCSO:0081, with "caused by Injury", would be cleaner. Regulated lytic programs (necroptosis, pyroptosis) release contents and damage signals, so they meet this definition despite being regulated; the Nomenclature Committee on Cell Death separates death modality by mechanism [S5, high], and the release needs a rule for whether "uncontrolled" refers to the mechanism or the outcome. Wished relation: "releases" (component to released content) instead of causes BCSO:0753.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
