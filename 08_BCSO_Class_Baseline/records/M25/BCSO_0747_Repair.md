---
id: BCSO:0747
label: Repair
module: M25
parent: BCSO:0014
constraints: A02, A22, A23, A47
predicates: none
links:
  - BCSOR:111 BCSO:0342 | inhibits: repair removes or replaces damage
  - BCSOR:016 BCSO:0051 | draws on reserve: repair consumes recovery reserve
  - BCSOR:044 BCSO:0748 | follows: repair proceeds as the defense response is resolved
  - BCSOR:025 BCSO:0157 | repair contributes to functional recovery without being identical to it
  - BCSOR:015 BCSO:0046 | consumes: repair consumes substrate, energy and time
  - BCSOR:028 BCSO:0161 | manifests as: substitution repair leaves a residual deficit such as scar
---
# BCSO:0747 Repair

## 1. Identity
ID BCSO:0747, label Repair, module M25 Defense, Immunity & Repair, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 1).
Definition: "Process that restores the structural integrity of damaged components by regeneration or substitution, as distinct from restoring function."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process whose product is structural, not functional. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
An instance restores structure at a damaged component: re-epithelialization of a wound, fibrous scar formation in a healed myocardial infarct, callus and remodelling in a fracture, tubular epithelial regeneration after acute kidney injury.
- Recovery process BCSO:0157: restores function, viable state, reserve or acceptable burden. Repair restores structure, and the two come apart in both directions: a scarred heart is repaired and not recovered, and a compensated patient may be functionally recovered with the damage still present [S1, high] [authoring judgment].
- Resolution BCSO:0748: terminates the defense response. Repair rebuilds; resolution switches off. Repair typically begins while resolution is under way and continues after it.
- Rehabilitation BCSO:0159 and Reconditioning BCSO:0160: restore performance and capacity, not structure.
- Replenishment BCSO:0056: restores a resource level, not a component's integrity.
- Regeneration and substitution are the two modes of this class, not separate in-scope classes; which one occurs decides whether a residual deficit follows.

## 4. Necessary conditions
- Pre-existing damage to a component (BCSO:0342).
- A process that restores structural integrity, by regenerating the original tissue or substituting another.
- Persistence of the restoration beyond the process. Remove this and the change was transient remodelling, not repair.

## 5. Required attributes
- `damaged_component_ref`, `mode` (regeneration or substitution), `extent_restored` with a measure.
- `resource_draw` (substrate, energy, time), `duration`, `residual_deficit` where substitution occurred, `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- inhibits (BCSOR:111) BCSO:0342 Damage: repair is the process that removes or replaces damage.
- draws on reserve (BCSOR:016) BCSO:0051 Recovery reserve: repair is one of the main demands on recovery reserve.
- follows (BCSOR:044) BCSO:0748 Resolution: repair proceeds as the defense response is terminated, and is impaired where resolution fails.
- contributes to (BCSOR:025) BCSO:0157 Recovery process: structural restoration contributes to functional recovery without being identical to it (A47).
- consumes (BCSOR:015) BCSO:0046 Resource: amino acids, oxygen, energy and time.
- manifests as (BCSOR:028) BCSO:0161 Residual deficit: substitution repair leaves scar, which is intact structure with reduced function.

## 7. Domain profile bindings
Wound healing and fracture healing have SNOMED CT process and finding codes, and healing stages have established clinical staging in wound care; a clinical profile binds those, while the distinction between regeneration and substitution is carried by the mode attribute rather than by a code [S4, moderate].

## 8. Physiological exemplar
A haemorrhage episode leaves three repair tasks on different clocks. Red cell mass is restored by erythropoiesis over weeks, with reticulocytosis beginning in two to three days [S1, high]. The vessel and tissue injury heals through haemostasis, inflammation, proliferation and remodelling, with collagen remodelling continuing for months and the final scar reaching about 70 to 80 percent of original tensile strength [S2, high]. Where ischaemia killed myocardium, repair is by substitution: the infarct is replaced by scar that is structurally intact and contractile only passively [S1, high].

## 9. Failure and pathophysiology
Repair fails by deficiency (malnutrition, hypoperfusion, glucocorticoid excess, diabetes), by excess (fibrosis, keloid, adhesions), and by ongoing damage that outpaces it [S2, high] [S3, moderate]. Where repair proceeds under unresolved inflammation it produces fibrosis rather than regeneration, which is why resolution failure and repair failure usually appear together [S3, high]. The reasoning error is reading structural healing as recovery: an intact scar means the structural task is finished, not that the function returned (A23, A47) [authoring judgment].

## 10. Observables and measurement
Structural endpoints: wound surface area (cm²) and closure time (days), radiographic union for fractures, haemoglobin and reticulocyte count for red cell mass, imaging of scar extent (late gadolinium enhancement as a percentage of myocardial mass) [S1, high] [S2, high]. These measure structure and must not be substituted for functional measures, which is the separation A47 requires. [authoring judgment]

## 11. Temporal behaviour
Haemostasis in minutes, inflammation for days, proliferation and re-epithelialization over days to weeks, remodelling over months; erythropoietic restoration of red cell mass takes weeks; bone union takes weeks to months [S1, high] [S2, high]. Repair is the slowest limb of recovery, which is why a recovery horizon declared in days can be met while repair is still in progress (A22).

## 12. Clinical reasoning use
Question: is the structure restored, by what mode, and what residual deficit does that mode leave? Ignoring the class merges two separately manageable tasks: a patient can be discharged functionally adequate with repair incomplete, and the follow-up obligations (anaemia, wound, scar, fibrosis) belong to repair, not to the acute problem [authoring judgment].

## 13. Intervention and pharmacological evidence
Repair is supported mainly by removing what blocks it: perfusion, oxygenation, nutrition and control of infection [Evidence: expert consensus] [S2, high]. Iron therapy supports erythropoietic repair after blood loss, and intravenous iron corrects post-operative anaemia faster than oral iron [Evidence: RCT] [S5, moderate]. Systemic glucocorticoids impair wound healing, a well-established effect that bears on patients receiving them during the repair phase [Evidence: mechanistic] [S6, moderate]. No agent reliably converts substitution repair into regeneration in human solid organs [Evidence: expert consensus] [S3, moderate].

## 14. Non-biological realization
Rebuild from parity or replicas: a degraded array reconstructing a failed disk's contents, or a corrupted file restored from a checksum-verified copy, where the restored object is structurally whole again [authoring judgment]. Mapping kind: functional; TM0. The counterpart is close for regeneration (byte-identical restoration) and useful for substitution (a stub or a lossy reconstruction that holds the shape but not the content), and it carries the resource cost (rebuild time, bandwidth) honestly, since rebuilds too compete with live work.

## 15. Mathematical representation
Damage declines as dD/dt = −r(R, S)·D with r the repair rate, a function of available recovery reserve R and substrate S, bounded by r_max; completion time to a fraction f of restoration is t_f = −ln(1 − f)/r for first-order repair. Where repair is by substitution, the restored structure carries a functional discount: F_restored = (1 − φ)·F_original with φ the substitution penalty, which is the formal statement of residual deficit.

## 16. Parameters and ranges
- reticulocyte response onset after blood loss | t_retic | 2 to 3 | days | [S1, high]
- time to restore red cell mass after significant blood loss | t_RBC | weeks | weeks | [S1, moderate]
- scar tensile strength relative to original tissue | f_strength | about 0.7 to 0.8 | fraction of original | [S2, high]
- wound remodelling duration | t_remodel | months | months | [S2, high]
- substitution penalty for scar replacing contractile tissue | phi | near 1 for contractile function | dimensionless | [authoring judgment]

## 17. Computational realization
A `RepairProcess` record `{component, mode, extent, rate, resource_draw, residual_deficit, interval}`. RT05 refuses to mark a recovery criterion met from structural endpoints alone (A47), and refuses a repair claim with no prior declared damage; RT11 keeps the repair obligations open after the acute episode closes, so an anaemia or wound follow-up is not lost at handoff (A24's concern); RT06 versions the damage and repair series separately so that ongoing damage outpacing repair is visible; RT08 schedules repair-supporting actions against the recovery reserve they consume. [authoring judgment]

## 18. Predicate roles
No predicate names Repair in its source basis. Repair status feeds the ResidualDeficitAcceptable and ReserveAdequate conjuncts of P009 Recovered, and incomplete repair under a normalized headline function is one of the standard cases of P010 ApparentRecovery [S7, high]. [authoring judgment]

## 19. Executable check
`validate_repair(r)` refuses a repair instance with no antecedent damage, refuses a structural completion claim used as evidence of functional recovery, refuses a substitution-mode repair recorded with no residual deficit, and refuses to close repair obligations while the damage series is still rising.

## 20. Falsifier
If a component's structural measures returned fully to baseline while its functional measures stayed unchanged at the impaired level across the declared horizon, with no other limiting factor, then structural restoration is not contributing to functional recovery in that case and the link this record asserts to BCSO:0157 would be wrong for it.

## 21. Competency questions
- Is the structure restored, and by regeneration or substitution?
- What residual deficit does the repair mode leave, and is it acceptable?
- Is repair outpacing ongoing damage?

## 22. Axiom bindings
- A02 State-time binding: repair extent is time indexed, since it is the slowest limb of recovery.
- A22 Recovery persistence: repair horizons (weeks to months) often exceed the declared recovery horizon and must be stated.
- A23 Recovery burden test: structural repair that leaves function dependent on compensation is not recovery.
- A47 Recovery process/state distinction: repair is a process, separate from a recovered state and from the assertion that criteria are met.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; red blood cells and erythropoiesis, and cardiac muscle chapters; edition and page to confirm.
- S2: Gurtner GC, Werner S, Barrandon Y and Longaker MT, 2008, Wound repair and regeneration, Nature 453(7193):314 to 321.
- S3: Wynn TA and Ramalingam TR, 2012, Mechanisms of fibrosis: therapeutic translation for fibrotic disease, Nature Medicine 18(7):1028 to 1040.
- S4: SNOMED International, SNOMED CT, wound healing and fracture healing concepts, https://browser.ihtsdotools.org.
- S5: Froessler B et al., 2016, The important role for intravenous iron in perioperative patient blood management in major abdominal surgery: a randomized controlled trial, Annals of Surgery 264(1):41 to 46.
- S6: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenocortical steroids chapter, adverse effects on wound healing; edition and page to confirm.
- S7: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P009 and P010.

## 24. Known gaps and limitations
The class is defined as structural restoration "as distinct from restoring function", but substitution repair restores structure while permanently reducing function, so instances of successful repair and of residual deficit coincide; nothing in the relation set expresses that the mode of repair determines the deficit, which this record has to carry in prose and in the substitution penalty of field 15. Parent Process BCSO:0014 is very general: Recovery process BCSO:0157 would be a closer parent if the release intended repair as a kind of restoration, and the choice should be stated rather than left to the reader. Wanted links (Tier 2 and higher): a fibrosis class and a regeneration/substitution mode vocabulary, neither in scope at Tier 1.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
