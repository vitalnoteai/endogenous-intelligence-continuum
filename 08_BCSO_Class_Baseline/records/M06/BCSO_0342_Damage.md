---
id: BCSO:0342
label: Damage
module: M06
parent: Quality
constraints: A02, A03, A07, A08, A53
predicates: none
links:
  - BCSOR:117 BCSO:0003 | quality of: damage inheres in a component, such as a myocyte population or a renal tubule
  - BCSOR:111 BCSO:0048 | inhibits: where it is not functionally silent, damage reduces the capacity of the component to realize its function
  - BCSOR:025 BCSO:0026 | contributes to functional loss once remaining capacity no longer meets demand
  - BCSOR:025 BCSO:0078 | contributes to dysfunction of the component or the system that contains it
  - BCSOR:028 BCSO:0095 | manifests as signs, biomarker release or imaging change, but not one to one (A09)
  - BCSOR:102 BCSO:0191 | indicated by: a biomarker such as cardiac troponin stands in for myocyte damage
  - BCSOR:070 BCSO:0226 | persists beyond the perturbing influence, which is what separates damage from transient impairment
  - BCSOR:037 BCSO:0126 | has severity: extent and depth of damage (infarct size, tubular necrosis extent)
  - BCSOR:044 BCSO:0343 | follows: damage is the product left after an injury process
---
# BCSO:0342 Damage

## 1. Identity
ID BCSO:0342, label Damage, module M06 Dysfunction & Pathology, RC-3.0 parent Quality (upper level), tier 1.
RC-3.0 definition: "Persistent alteration of a component's structure or encoded information that outlasts the perturbing influence and may or may not impair function."
Development record. RC-3.0 definition controls.

## 2. Ontological category
A quality inhering in a component: a lasting structural or informational state of the bearer, independent of whether the bearer is currently performing. Parent Quality fits. It is not a process (that is Injury BCSO:0343) and not the loss of output (that is Functional loss BCSO:0026). [authoring judgment]

## 3. Scope and distinctions
An instance names a component, the structural or informational alteration, the capacity it reduces where it reduces one, and evidence that the alteration outlasts its cause. Necrotic myocardium after coronary occlusion, a DNA double-strand break left unrepaired, and acute tubular necrosis after hypoperfusion are instances.
- Injury BCSO:0343: the process that produces damage. Test: is it a quality present now, or an event that happened? Damage can be present long after injury ended.
- Dysfunction BCSO:0078: a system state of deviant function. Test: damage may exist with normal function (redundancy, reserve, compensation) and dysfunction may exist without damage (stunned myocardium, drug effect).
- Functional loss BCSO:0026: reduced output. Test: remove the demand; damage remains, functional loss may not be expressed.
- Resource deficit BCSO:0057: a shortfall of a supply, reversible by replenishment. Test: does restoring the supply restore capacity? If yes, it was a deficit, not damage.
- Defense-induced damage BCSO:0746 (Tier 1, M25): a subclass whose cause is the host's own defence.

## 4. Necessary conditions
- A named bearer component. Without it, the "damage" is a statement about a system output.
- An alteration of structure or encoded information, not merely of current activity.
- Persistence after the perturbing influence has ended. If the alteration resolves as soon as the cause is removed, it is impairment, not damage.
Not necessary: a reduction in capacity to realize a declared function. RC-3.0 makes functional impairment optional, so a functionally silent alteration, such as a scar in a redundant region, is damage; where capacity is reduced, the reduction may also be masked by reserve.

## 5. Required attributes
- `bearer_ref` (Component), `alteration_kind` (structural, informational), `capacity_ref` and estimated capacity fraction lost where function is impaired, `functional_impairment` (impairing, silent, unknown), `extent` with unit, `cause_ref` (Injury) if known, `evidence[]`, `scale` (molecular, cellular, tissue, organ; A53), `time` of assessment (A02), `reversibility` (repairable, irreversible, unknown).

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0003 Component: damage inheres in a component.
- inhibits (BCSOR:111) BCSO:0048 Capacity: necrosis removes contractile units and so lowers maximal stroke work. The link holds for impairing damage; a functionally silent alteration bears no capacity link and is held by the quality of and persists for links alone.
- contributes to (BCSOR:025) BCSO:0026 Functional loss: once remaining capacity is below demand.
- contributes to (BCSOR:025) BCSO:0078 Dysfunction: of the component and the containing system.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: Q waves, wall-motion abnormality, raised creatinine.
- indicated by (BCSOR:102) BCSO:0191 Biomarker: troponin for myocyte damage.
- persists for (BCSOR:070) BCSO:0226 Persistence: outlasting the cause is part of the definition.
- has severity (BCSOR:037) BCSO:0126 Severity: extent and depth.
- follows (BCSOR:044) BCSO:0343 Injury: damage is what injury leaves.
- Incoming: Injury BCSO:0343 and Restoration injury BCSO:0344 cause it; Defense-induced damage BCSO:0746 is a subclass. Repair BCSO:0747 (Tier 1, M25) acts on it (field 24).

## 7. Domain profile bindings
Not warranted: damage is a domain-neutral quality; clinical codes exist only for specific damaged structures (myocardial infarction, acute tubular necrosis) and belong in their domain profiles.

## 8. Physiological exemplar
Myocardial ischaemia: contractility is lost within about a minute of severe ischaemia, but this is reversible; irreversible myocyte damage begins after roughly 20 to 40 minutes and a wavefront of necrosis spreads from subendocardium outward over hours [S1, high]. Cardiac troponin above the 99th percentile upper reference limit is the criterion for myocardial injury in the Fourth Universal Definition [S2, high]. In haemorrhagic shock, prolonged hypoperfusion leaves acute tubular necrosis that persists after the circulation is restored [S1, high].

## 9. Failure and pathophysiology
Damage accumulates silently while reserve absorbs it: a kidney can lose a large fraction of nephrons before creatinine rises [S1, high]. The reasoning failure is to infer "no damage" from normal output (A07, A08): compensation and reserve hide it until a second hit exposes it. The opposite failure is to read every functional loss as damage; stunned myocardium recovers fully over days without necrosis [S1, high]. [authoring judgment]

## 10. Observables and measurement
Damage is observed only through proxies, never directly as capacity (A03): biomarker release (cardiac troponin, ng/L, assay-specific 99th percentile) [S2, high], imaging (late gadolinium enhancement on cardiac MRI for infarct extent) [S2, high], histology, or a fall in maximal rather than resting performance (stress testing) [authoring judgment]. Biomarker kinetics confound timing: troponin rises over hours and stays elevated for days [S2, high].

## 11. Temporal behaviour
Damage begins at the end of a tolerance interval (minutes for myocytes and neurons) [S1, high], then evolves: necrosis completes over hours, repair and fibrosis over weeks [S1, high]. Persistence is part of the class; resolution happens only through repair or replacement, not through removal of the cause. [authoring judgment]

## 12. Clinical reasoning use
Question: is the component structurally altered, or only performing badly now? The answer decides prognosis (damage limits future capacity) and treatment (restore supply versus protect, repair or replace). Ignoring the distinction leads to discharging a patient whose output is normal but whose reserve was spent on hidden damage. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: interventions act on the injury process that produces damage or on repair that removes it, so their evidence is recorded under Injury BCSO:0343, Restoration injury BCSO:0344 and Repair BCSO:0747.

## 14. Non-biological realization
Corrupted model weights or a corrupted database page; a cracked turbine blade; a degraded search index that still serves results from a replica. Each persists after the fault ends and lowers capacity whether or not current output is affected [authoring judgment]. Mapping kind: structural; TM0.

## 15. Mathematical representation
Let K_0 be the intact capacity of a component and D(t) ∈ [0, 1] the damage fraction, so K(t) = K_0 · (1 − D(t)). Damage evolves as dD/dt = g(s(t), D) − r(D, t), where g ≥ 0 is the accrual rate under stress s (zero while s is within tolerance) and r ≥ 0 is the repair rate. The persistence condition is that, after the stress ends at t_s, D(t) > 0 for t > t_s in the absence of repair (r = 0), so damage is a state variable with memory, unlike impairment, which is a function of current s alone. Functional loss is expressed only when demand L(t) > K(t). Under RC-3.0 impairment is optional, so a record may carry D > 0 with no reduction in K where the altered units are redundant; the mapping from D to K is declared per profile and is not part of the class. [S3, moderate] [authoring judgment]

## 16. Parameters and ranges
- time to loss of myocardial contractility in severe ischaemia | t_contract | about 1 | min | [S1, high]
- time to onset of irreversible myocyte damage in severe ischaemia | t_irrev | about 20 to 40 | min | [S1, high]
- troponin threshold for myocardial injury | cTn_99 | assay-specific 99th percentile of a healthy reference population | ng/L | [S2, high]
- damage fraction | D | 0 to 1 | dimensionless | [authoring judgment]

## 17. Computational realization
A `Damage` quality record `{bearer_ref, alteration_kind, capacity_ref, D_estimate, uncertainty, evidence[], scale, assessed_at, reversibility}`. RT06 (event-sourced state store) holds it as persistent state, not as a recomputed function of current observations, so that it survives normalization of the output. RT05 (semantic validator) refuses to clear a damage record because output returned to target; only repair evidence or a new assessment clears it. RT11 (monitor) uses D to reduce the reserve available to P005 ReserveAdequate and to keep P009 Recovered from being asserted on output alone. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Damage in its source basis; damage feeds P005 ReserveAdequate and P009 Recovered indirectly through reduced capacity and residual deficit, not as a predicate argument.

## 19. Executable check
`validate_damage(d)` refuses a damage record with no bearer component, one whose only evidence is a fall in current output (that is functional loss), and one whose alteration resolved when the cause was removed (that is impairment). It does not refuse a record for lack of functional impairment, since RC-3.0 makes impairment optional, but it does refuse one that declares `functional_impairment` silent while claiming a capacity link. It returns UNKNOWN for damage when proxies are absent rather than FALSE (A12).

## 20. Falsifier
If the structural or informational alteration itself was shown to have resolved as soon as the perturbing influence was removed, with no repair process, the alteration was not damage and the record's evidence was misread. A return to full maximal capacity does not on its own falsify the claim: under RC-3.0 damage may be functionally silent, so the falsifier runs on the persistence of the alteration, not on capacity.

## 21. Competency questions
- Is this component structurally damaged, or only underperforming under current conditions?
- How much capacity has damage removed, and is the loss currently masked by reserve or compensation?
- Does the damage persist now that the cause has ended?

## 22. Axiom bindings
- A02 State-time binding: damage is assessed at a time and its extent changes with repair.
- A03 Observation-state separation: troponin or imaging is evidence of damage, not the damage.
- A07 Compensation distinction: compensation can preserve output over damaged components.
- A08 Health beyond output: normal output does not exclude damage.
- A53 Scale binding: damage at cellular scale need not appear at organ scale.

## 23. Source register
- S1: Kumar V, Abbas AK and Aster JC, 2020, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier; chapters on cell injury and the heart; edition and page to confirm.
- S2: Thygesen K, Alpert JS, Jaffe AS et al., 2018, Fourth Universal Definition of Myocardial Infarction (2018), Circulation 138(20):e618 to e651, doi:10.1161/CIR.0000000000000617.
- S3: Hoeijmakers JHJ, 2009, DNA damage, aging, and cancer, New England Journal of Medicine 361(15):1475 to 1485, doi:10.1056/NEJMra0804615.

## 24. Known gaps and limitations
RC-3.0 C059 removed the requirement that damage "reduces its capacity to realize function" and made functional impairment optional, so the functionally silent alterations this record flagged (a scar in a redundant region) are now in scope and profiles no longer have to decide whether they count; fields 4, 15, 19 and 20 were brought into line, and the capacity link in field 6 now holds only for impairing damage. Repair BCSO:0747 (Tier 1, M25) is the natural process acting on damage, but no relation fits from the damaged quality to the repair that removes it ("repaired by" is wished for); BCSOR:111 inhibits is used for the reverse direction only. The damage fraction D in field 15 is a modelling convenience; for most tissues it cannot be measured, only estimated.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
