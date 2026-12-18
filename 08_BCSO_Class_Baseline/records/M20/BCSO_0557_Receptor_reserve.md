---
id: BCSO:0557
label: Receptor reserve
module: M20
parent: BCSO:0050
constraints: A01, A06, A45, A53
predicates: none
links:
  - BCSOR:113 BCSO:0052 | defined against: the reserve is the target fraction spare relative to the response demanded of the system
  - BCSOR:097 BCSO:0548 | coupled to: reserve is why the maximal response is reached below full occupancy
  - BCSOR:025 BCSO:0530 | contributes to: spare targets move the half-maximal concentration below the dissociation constant
  - BCSOR:026 BCSO:0651 | mediated by: downstream amplification is what makes targets spare
  - BCSOR:018 BCSO:0543 | constrained by: the system maximum is the ceiling that reserve protects and cannot exceed
---
# BCSO:0557 Receptor reserve

## 1. Identity
ID BCSO:0557, label Receptor reserve, module M20 Pharmacodynamics & Modulation, RC-3.0 parent BCSO:0050 Reserve capacity.
RC-3.0 definition: "A system quality in which maximal response occurs at less than full target occupancy, so a fraction of targets is spare."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A system quality, not a property of a ligand or of a receptor in isolation: the same receptor in two tissues has different reserve because the downstream amplification differs. The release parent Reserve capacity BCSO:0050 fits well, since reserve is defined there as accessible capability beyond current demand, and the "demand" here is the response the system is being asked to produce. [authoring judgment]

## 3. Scope and distinctions
An instance is one agonist, one target, one system and one response: noradrenaline at alpha-1 adrenoceptors in a large conduit artery, where a substantial reserve exists for the contractile response; the same pair in a preparation with few receptors and little amplification, where none does. Reserve is agonist-specific: a partial agonist may have no reserve in a system where a full agonist has a large one [S1, high].
- Occupancy BCSO:0548: the fraction bound. Reserve is the statement that the fraction needed for the maximal response is below 1; the two are inseparable but distinct, one a state and one a system quality.
- Efficacy BCSO:0521 and Intrinsic efficacy (BCSO:0565, Tier 3): properties of the ligand-target pair. Reserve is the system's contribution to the same arithmetic, which is why tau in the operational model mixes the two (tau = R_total/K_E).
- Potency BCSO:0530: reserve is the usual reason EC50 falls below K_D, so a record that reports potency without reserve cannot be read back as affinity.
- Reserve capacity BCSO:0050 and Recovery reserve BCSO:0051: the general classes. Receptor reserve is their pharmacological case and inherits the obligation to say what demand it is measured against (A06).
- Signal amplification BCSO:0651: the mechanism that creates reserve. Reserve is the resulting quality, measured in spare targets, not in gain.
- Spare capacity in the circulation (for example preload reserve): a different reserve in the same patient; the two are not interchangeable and must be kept at their declared scales (A53).

## 4. Necessary conditions
- A measurable maximal response for the agonist in that system. With no attainable maximum there is nothing for reserve to be spare relative to.
- A separable measure of occupancy or of affinity, since the claim is a comparison between the occupancy at maximal response and full occupancy.
- A declared response and system. Remove either and the statement "a fraction is spare" has no referent (A45).
- Amplification or excess target number downstream of binding; with one-to-one coupling between occupied target and response unit, reserve is zero by construction.

## 5. Required attributes
- `agonist_ref`, `target_ref`, `response_measure` with unit, `system_ref`, `f_occ_at_Emax` with uncertainty, `reserve_fraction` (1 - f_occ_at_Emax), `tau` where the operational model is fitted, `method` (irreversible inactivation, comparison of EC50 with K_D, model fit), `R_total` where known, `time` of measurement (A02-adjacent).

## 6. Connections
- is_a BCSO:0050 Reserve capacity (release parent).
- defined against (BCSOR:113) BCSO:0052 Demand: the spare fraction is spare relative to a stated response demand, and the same system has no reserve for a larger demand.
- coupled to (BCSOR:097) BCSO:0548 Occupancy: reserve is the statement that the occupancy at the maximal response is below 1, so the two classes are read together or not at all.
- contributes to (BCSOR:025) BCSO:0530 Potency: with reserve, EC50 = K_A/(1 + tau) lies below the dissociation constant, which is why potency must not be read back as affinity.
- mediated by (BCSOR:026) BCSO:0651 Signal amplification: the cascade between target and response is what makes a fraction of targets unnecessary at the ceiling.
- constrained by (BCSOR:018) BCSO:0543 Maximal effect: reserve protects the system maximum against partial target loss but cannot raise it.
- Incoming: Agonist BCSO:0517, Partial agonist BCSO:0528, Efficacy BCSO:0521 and Pharmacological target BCSO:0529 all name it (their Tier 1 records record it as a wanted link); Irreversible antagonism BCSO:0542 and Desensitization BCSO:0328 consume it, since both remove functional targets and so spend the reserve before the ceiling moves.

## 7. Domain profile bindings
Not warranted: reserve is a fitted system property of one agonist-target-response triple, and no clinical or standards vocabulary carries a code for it or for the occupancy at which a maximal response occurs. [authoring judgment]

## 8. Physiological exemplar
Vascular smooth muscle under alpha-1 adrenergic stimulation. In classical experiments with irreversible alpha-adrenoceptor blockade by a haloalkylamine, progressive inactivation of receptors first shifted the agonist concentration-response curve rightward with the maximum intact, and only after a substantial fraction had been removed did the maximum fall: that two-stage behaviour is the operational definition of reserve, and it was the method by which the agonist dissociation constant was separated from efficacy [S2, moderate] [S1, high]. The clinical reading in shock: a patient whose alpha-1 receptor population has been partly lost or uncoupled, after prolonged catecholamine exposure, may first need more noradrenaline for the same mean arterial pressure (a potency shift) and only later become unable to reach the pressure target at any rate (a ceiling fall) [S1, high] [S3, moderate]. The titration target itself is 65 mmHg in septic shock [S4, high].

## 9. Failure and pathophysiology
Reserve is consumed silently. Desensitization BCSO:0328, down-regulation and irreversible blockade all remove functional targets, and while reserve lasts the only visible change is a rightward shift that looks like a dosing problem; when it is exhausted the maximum falls and the patient becomes refractory [S1, high]. This is the same phase structure as compensation elsewhere in the baseline: an apparently stable output while a margin is spent, then a fast change when it is gone, and the same lesson that an unchanged peak response is not evidence of an intact system [S5, moderate]. The reasoning failure is to treat the shift phase as a titration issue and miss that the margin is being spent, so that the ceiling fall arrives unanticipated [authoring judgment].

## 10. Observables and measurement
Three methods. Partial irreversible inactivation (the Furchgott method): compare equi-effective agonist concentrations before and after inactivation to obtain K_A and the reserve [S2, moderate]. Comparison of the fitted EC50 with an independently measured K_D for the same pair: a large ratio implies reserve, with the ratio 1 + tau [S6, high]. Operational model fitting, giving tau directly, with reserve as tau/(1 + tau) of the response reachable at submaximal occupancy [S6, high]. Units: occupancy and reserve fraction dimensionless, 0 to 1; tau dimensionless. Limits: all three are preparation-specific and are not transportable between tissues or between a cell line and an intact vascular bed (A53); the first requires an irreversible agent and destroys the preparation's prior state [S1, high].

## 11. Temporal behaviour
As a system quality, reserve changes on the time scale of its target population and its coupling: minutes to hours for uncoupling and internalisation, hours to days for down-regulation and for resynthesis after irreversible block [S1, high]. It therefore has a slow trajectory under sustained agonist exposure, which is why a vasopressor requirement that creeps upward over hours is a reserve statement and not a measurement artefact [S1, high] [S3, moderate].

## 12. Clinical reasoning use
Question: when the dose of this agonist has to rise, is the system losing sensitivity or approaching its ceiling? The reserve concept is what makes the two distinguishable, because a rightward shift with an intact maximum and a fall in the maximum are different phases of the same loss. Ignoring it conflates them, and the cost is a missed warning: the shift phase is the only part of the trajectory in which more drug still works [S1, high] [authoring judgment]. Reserve also explains why partial agonists and low-efficacy agents behave differently across tissues in the same patient, which matters whenever an agent is chosen for one organ's response and judged by another's [S1, high].

## 13. Intervention and pharmacological evidence
The reserve argument is the standard mechanistic account of why irreversible or long-residence antagonists first shift and then depress agonist curves, and of why partial agonists act as agonists in high-reserve tissues and as antagonists in low-reserve ones; this is mechanistic pharmacology rather than trial evidence [Evidence: mechanistic] [S1, high] [S6, high]. In septic shock, escalating vasopressor requirement with a maintained pressure response is managed by titration to the pressure target rather than to a fixed rate, which is guideline practice and is consistent with, though not evidence for, the reserve account [Evidence: guideline] [S4, high]. Reserve is also the mechanistic reason that occupancy-based dose selection must be anchored to a response measure in the intended tissue rather than to occupancy alone [Evidence: mechanistic] [S7, high].

## 14. Non-biological realization
Over-provisioned units whose output saturates downstream: an ensemble whose aggregate behaviour is unchanged when a fraction of its heads or experts is ablated, because the readout stage was already saturated. Partial ablation first changes sensitivity, raising the input strength needed for the same output, and only later lowers the ceiling, which is the same two-phase signature. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
In the operational model (Black and Leff), with transducer ratio tau = R_total/K_E, the observed half-maximal concentration is EC50 = K_A/(1 + tau) and the observed ceiling is E_max·tau/(1 + tau). Reserve exists when tau > 1, and the occupancy at the maximal response is approximately f_occ(E_max) = 1/(1 + tau) when the response is near saturation, so the spare fraction is 1 - 1/(1 + tau) = tau/(1 + tau). Removing a fraction q of targets scales tau to tau(1 - q): the ceiling is preserved while tau(1 - q) remains >> 1 and falls thereafter, which gives the shift-then-depress signature, and the critical loss fraction is approximately 1 - 1/tau [S6, high] [S8, high].

## 16. Parameters and ranges
- transducer ratio, the operational efficacy parameter that carries reserve | tau | > 1 indicates reserve; >> 1 in high-amplification tissue | dimensionless | [S6, high]
- occupancy at which the maximal response is reached | f_occ | 1/(1 + tau), hence below 1 whenever reserve exists | dimensionless | [S6, high]
- spare fraction of the target population at the maximal response | R_spare | tau/(1 + tau) | dimensionless | [S6, high]
- fraction of targets that can be lost before the system maximum falls | f_loss,crit | approximately 1 - 1/tau | dimensionless | [S8, high]
- ratio of the measured dissociation constant to the fitted half-maximal concentration | K_D/EC50 | 1 + tau; equals 1 when there is no reserve | dimensionless | [S6, high]
- half-maximal effective concentration implied by reserve | EC50 | K_A/(1 + tau) | mol/L | [S6, high]
- system maximum implied by the model | E_max | E_max · tau/(1 + tau) of the system ceiling | response units of the declared measure | [S6, high]
- mean arterial pressure target that fixes the response demand against which vascular reserve is judged in septic shock | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
A `ReceptorReserve` system-quality record `{agonist_ref, target_ref, response_measure, system_ref, tau, f_occ_at_Emax, reserve_fraction, method, source_ref, t}`, attached to the triple of agonist, target and system and never to the drug. RT04 (type and unit checker) enforces dimensionless bounded fields; RT05 (semantic validator) refuses a reserve claim with no response measure or no system, and refuses to transport a reserve value between systems without a declared transport assumption (A53); RT07 uses tau to convert occupancy into predicted response and to recompute the expected effect of a declared target loss; RT08 (reserve accounting, which already tracks BCSO:0050) carries receptor reserve as a pharmacological reserve channel so that the shift phase is visible as reserve consumption rather than as a dosing adjustment; RT11 (monitor) raises an alert when the ratio of required dose to the initial dose grows while the achieved response is unchanged, which is the signature of reserve being spent. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. Receptor reserve is a direct input to P005 ReserveAdequate when the reserve in question is pharmacological: a system whose pressure target is being met only at near-full occupancy has no margin for a further insult, and that is a reserve-adequacy statement, not a response statement [S9, high]. It also conditions P002 Compensated and P003 StrainedCompensation, since a maintained output at a rising control effort, here a rising dose for the same effect, is the strained case, and P017 ReassessmentRequired, since the transition from shift to ceiling fall is the point at which the mechanism assessment must be reopened.

## 19. Executable check
`reserve(tau, f_occ_at_Emax, loss_fraction)` returns the spare fraction and the predicted phase (shift, shift-and-depress, depress) for a declared target loss. It refuses a reserve claim without a declared response measure and system; refuses to infer reserve from a single EC50 with no independent affinity measurement or model fit, since the ratio is the whole evidence; refuses to report reserve as a property of a drug rather than of a triple; refuses to predict the ceiling from tau when the declared loss fraction exceeds 1 - 1/tau without reporting the ceiling fall; and refuses to treat an unchanged maximum as evidence that the target population is intact.

## 20. Falsifier
If, in a system recorded as having substantial reserve, progressive irreversible inactivation of the target lowered the maximal response from the first increment, with no prior rightward shift of the curve, the reserve claim for that triple would be false. At class level: if no system anywhere showed a dissociation between the agonist dissociation constant and the half-maximal effective concentration after partial target inactivation, the concept would have no empirical content.

## 21. Competency questions
- Does a rising dose requirement in this patient reflect lost sensitivity with an intact ceiling, or an approaching ceiling?
- How much of this target population can be lost, or blocked, before the maximal response falls?
- Can a partial agonist produce the needed response in this tissue, or is the reserve here too small?

## 22. Axiom bindings
- A01 Contextualized identity: a reserve value holds for one agonist, target, response and system.
- A06 Reserve contextuality: the spare fraction is spare only relative to a stated demand, which is why BCSOR:113 points at Demand BCSO:0052.
- A45 Reference contextuality: tau and the occupancy at the maximum are reported against the named reference agonist, response and preparation.
- A53 Scale binding: reserve measured in a cell line or an isolated vessel is not the reserve of an intact vascular bed.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, spare receptors, partial agonism and desensitization (chapter and page to confirm).
- S2: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Research 3:21 to 55; page range not independently verified.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: BCSO-UBSRL development baseline, haemorrhage case run lesson: heart rate alone is not a valid control-effort signal, and an unchanged output does not show an intact margin; recorded in AUTHORING_BRIEF.md.
- S6: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S7: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter (edition and page to confirm).
- S8: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S9: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002, P003, P005 and P017.

## 24. Known gaps and limitations
Release finding: the label says "receptor" while the definition says "target", and the module's own Pharmacological target BCSO:0529 covers enzymes, channels and transporters, for which the same arithmetic holds; "target reserve" would match the definition, and the record reads the label as historical. Second finding: the parent Reserve capacity BCSO:0050 is defined in terms of capability beyond current demand, but nothing in the RC-2.2 core, carried into RC-3.0 obliges a reserve to name its demand, so A06 and the BCSOR:113 link do that work here; a release that made the demand a required attribute of BCSO:0050 would remove the need. Third: reserve is agonist-specific, which the definition does not say; a system has reserve for a full agonist and none for a partial agonist at the same target, and a profile that records reserve per target rather than per triple will be wrong. Fourth: the shift-then-depress trajectory is the pharmacological twin of compensation and decompensation in M05, but there is no relation in this release that says "is the same dynamical pattern as", so the parallel is prose only. Wanted links: BCSOR:097 BCSO:0565 Intrinsic efficacy, Tier 3; BCSOR:027 BCSO:0571 Stimulus-response coupling efficiency, Tier 3 (which is the tau-bearing class proper).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
