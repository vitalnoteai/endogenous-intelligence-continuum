---
id: BCSO:0526
label: Modulator
module: M20
parent: Role
constraints: A01, A16, A21, A36
predicates: none
links:
  - BCSOR:110 BCSO:0574 | role of: an administered agent bears the modulator role when its effect is a parameter change
  - BCSOR:121 BCSO:0013 | modulates: a modulator changes a parameter of a declared function
  - BCSOR:122 BCSO:0529 | acts at: the modulator's effect is initiated at a pharmacological target
  - BCSOR:003 BCSO:0525 | a modulator participates in the modulation process it produces
  - BCSOR:039 BCSO:0139 | targets: the function or variable the modulator is aimed at, as distinct from the target it acts at
---
# BCSO:0526 Modulator

## 1. Identity
ID BCSO:0526, label Modulator, module M20 Pharmacodynamics & Modulation, RC-3.0 parent Role.
RC-3.0 definition: "An entity bearing the role of producing modulation of a target function through a specific interaction with a target."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A role, borne by a drug, hormone, transmitter or other control input, defined by the process it produces (Modulation BCSO:0525) and by the interaction through which it produces it. The definition's two "target" uses are different: the target function that is modulated, and the pharmacological target acted at. Parent Role fits. [authoring judgment]

## 3. Scope and distinctions
An instance is an entity named with both targets: a positive allosteric modulator at a receptor, raising the sensitivity of the synapse that receptor serves; a beta-blocker, lowering the gain of the chronotropic limb of the baroreflex; noradrenaline acting tonically to set reflex gain.
- Ligand BCSO:0523: defined by binding, which asserts nothing about function. Many ligands are not modulators, and a modulator that acts on gene expression or on a physical property need not be a ligand.
- Agonist BCSO:0517: supplies drive. The same molecule can be an agonist at one target and a modulator of a function; the roles are assigned per claim, not per molecule.
- Inhibitor and Activator (BCSO:0540 and BCSO:0532, Tier 2): subclasses by direction on a non-receptor target.
- Modulatory signal BCSO:0633 (M22): the signal, where this class is the entity bearing the role; for a diffusible transmitter the two coincide, for a drug they do not.
- Intervention BCSO:0133: the act of administering a modulator. The modulator is not the intervention.

## 4. Necessary conditions
- A declared target function and the parameter of it that is changed. Remove the function and the role has no content.
- A specific interaction with a pharmacological target, which the definition requires. An entity whose route of action is unknown is a candidate modulator; the profile should mark it so.
- Production of modulation rather than drive, inherited from BCSO:0525: removing the entity must leave the function running.

## 5. Required attributes
- `entity_ref`, `pharmacological_target_ref` (BCSO:0529), `modulated_function_ref`, `parameter`, `direction`, `magnitude` with unit, `ceiling`, `mechanism_ref` (BCSO:0524), `origin` (endogenous or administered), `reversibility` (A36), and for therapeutic use expected response and monitoring criterion (A16, A21).

## 6. Connections
- is_a Role (upper level, not one of the 300).
- role of (BCSOR:110) BCSO:0574 Administered agent: an infused or ingested agent bears this role when what it does is tune a function.
- modulates (BCSOR:121) BCSO:0013 Function: the role's defining relation to the function whose parameter changes.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the locus where the interaction occurs, which the definition requires to be specific.
- participates in (BCSOR:003) BCSO:0525 Modulation: the entity is the agent participant of the process.
- targets (BCSOR:039) BCSO:0139 Intervention target: what the modulation is aimed at clinically, which is usually a variable or function rather than the molecular target.
- Incoming: Activator BCSO:0532 and Inhibitor BCSO:0540 are subclasses; Pharmacological target BCSO:0529 is its site of action; Off-target effect BCSO:0527 arises when it acts at an unintended target.

## 7. Domain profile bindings
Not warranted: the role pairs an entity with a modulated function and a parameter, and no external terminology carries that pairing; substance codes name the entity and would lose the functional claim. [authoring judgment]

## 8. Physiological exemplar
Two modulators in one shocked patient. Chronic metoprolol bears the modulator role with pharmacological target beta-1 adrenoceptor and modulated function the chronotropic limb of the baroreflex, parameter gain, direction down [S1, high] [S2, high]. Infused noradrenaline bears two roles at once: agonist at alpha-1 adrenoceptors, where it supplies vasoconstrictor drive, and, at tonic concentrations, modulator of reflex gain. Treating it only as a modulator would predict no effect in a denervated vascular bed, which is wrong; treating metoprolol only as an antagonist would miss that the baroreflex continues to work with a lowered chronotropic gain [S3, moderate] [authoring judgment].

## 9. Failure and pathophysiology
The role fails when the modulated function is absent or already saturated: a positive allosteric modulator does nothing without the endogenous ligand, which is its safety advantage and its limitation [S1, high]. It fails by ceiling, because cooperativity-based modulation saturates [S4, high]. It becomes pathological when chronic: sustained modulation of a set point is the mechanism of allostatic load BCSO:0070 and of withdrawal rebound after the modulator stops [S1, high]. Reasoning failure: classifying by molecule rather than by claim, so that one entry in a formulary is forced to be either an agonist or a modulator when the honest answer depends on the function under discussion.

## 10. Observables and measurement
The role is evidenced by a change in a relationship: a shift in a concentration-response or stimulus-response curve in the presence of the entity, a changed dose ratio, or a changed reflex sensitivity (for example ms/mmHg for baroreflex sensitivity) [S4, high] [S5, moderate]. Procedures: paired curves with and without the entity, probe-dependence testing for allosteric agents, and ceiling determination by increasing concentration until the shift stops growing [S4, high]. Limits: a single-point measurement cannot establish the role, and an allosteric effect measured with one probe may not transfer to another.

## 11. Temporal behaviour
Onset and offset follow exposure for reversible modulators (minutes for esmolol, hours for metoprolol), and target resynthesis for irreversible ones [S1, high] [S6, moderate]. Where the modulated parameter is plasticity or expression, the role's effect outlasts exposure by hours to days, which is why reversibility must be declared (A36) [S1, high].

## 12. Clinical reasoning use
Question: which of this patient's functions have had their parameters changed by something already on board, and by how much? That question is asked before the first intervention, because the answers determine which monitoring channels are trustworthy and which responses are available. The error from ignoring the class is to read a modulated system as an unmodulated one: in the beta-blocked bleeding patient, the baroreflex is working at reduced chronotropic gain and the patient can be in class II haemorrhage with a near-normal heart rate [S2, high] [S7, moderate].

## 13. Intervention and pharmacological evidence
Modulators are chosen where preserving the native signal's pattern matters and where a ceiling is wanted for safety; allosteric modulation at ligand-gated channels is the standard worked example [Evidence: mechanistic] [S1, high]. In critical care, the modulator reasoning appears as a warning rather than a therapy: pre-existing rate-limiting medication is listed among the factors that mask the circulatory response to haemorrhage [Evidence: guideline] [S2, high]. Where a modulator is used therapeutically in shock, for example vasopressin added to noradrenaline, the guideline recommendation is to add rather than to escalate one agent [Evidence: guideline] [S8, high].

## 14. Non-biological realization
A steering vector, adapter, control token or configuration value that changes how a running model behaves without replacing its computation: it must be applied to a model that is already doing the task, and its effect has a ceiling set by how far the parameter can move. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
A modulator is a parameter map M: theta -> theta' on the modulated function's parameters, with a magnitude that depends on its own occupancy: theta'([B]) = theta·(1 + (m_max - 1)·[B]/([B] + K_B)), saturating at m_max as [B] >> K_B. For an allosteric modulator acting on affinity and efficacy, the ternary complex form gives apparent constants K_A' = K_A(1 + [B]/K_B)/(1 + alpha[B]/K_B) and apparent efficacy tau' = tau·(1 + beta[B]/K_B)/(1 + [B]/K_B), so alpha and beta carry direction and the saturation carries the ceiling [S4, high] [S9, high].

## 16. Parameters and ranges
- modulator concentration at its site | [B] | exposure-model dependent | mol/L | [S4, high]
- modulator dissociation constant at its own target | K_B | per modulator-target pair | mol/L | [S4, high]
- maximum parameter multiplier at saturating modulator | m_max | equals alpha for affinity modulation and beta for efficacy modulation | dimensionless | [S9, high]
- affinity cooperativity | alpha | > 1 positive, < 1 negative | dimensionless | [S9, high]
- efficacy cooperativity | beta | > 1 positive, < 1 negative | dimensionless | [S9, high]
- esmolol blood half-life, a short-acting modulator of chronotropic gain | t_half_esmolol | about 9 | min | [S6, moderate]

## 17. Computational realization
A `ModulatorRole` edge `{entity_ref, pharmacological_target_ref, modulated_function_ref, parameter, direction, m_max, K_B, reversibility, origin}`, distinct from the ligand and agonist edges so that one substance can hold several roles with different claims. RT03 (ontology and profile resolver) resolves both targets; RT05 (semantic validator) refuses a modulator edge that names no modulated function or no parameter, and refuses to treat it as a drive term in the dynamics; RT07 applies it as a parameter transform and propagates the ceiling; RT11 (monitor) downgrades the evidential weight of channels whose gain the modulator has lowered; RT09 (assurance kernel) requires reversibility and ceiling before an escalation plan leans on further modulation (A36). [authoring judgment]

## 18. Predicate roles
No release predicate names this class. An active modulator changes which channels P002 Compensated and P003 StrainedCompensation may read, since the text inherited from RC-2.2 for P003 requires control effort to be assessed on profile-named channels and not a single proxy [S10, high]. A modulator proposed as therapy is an action argument to P007 ActionAdmissible and must satisfy P018 MechanismMatched through its mechanism-of-action record.

## 19. Executable check
`modulator_valid(edge)` requires an entity, a pharmacological target, a modulated function, a parameter, a direction and either a ceiling or an explicit declaration that the mechanism is non-saturable. It refuses an edge naming only one of the two targets; refuses to classify an entity as a modulator of a function that is not represented in the model; refuses an unbounded magnitude for a cooperativity-based mechanism; and refuses to let a modulator stand in for a drive input when the native signal is absent.

## 20. Falsifier
If the entity produced its full effect in a preparation where the modulated function was absent, it is not modulating that function but driving something else. If removing the entity left the function's stimulus-response relationship unchanged in slope, threshold and set point, it was not modulating at all. If raising its concentration produced an unbounded parameter shift, the mechanism is not the cooperative one claimed.

## 21. Competency questions
- Which function has this entity changed, at which parameter, through which target, and up to what ceiling?
- Does this entity require the native signal to be present to do anything?
- When the entity is withdrawn, does the parameter return, and on what time course?

## 22. Axiom bindings
- A01 Contextualized identity: the role is asserted relative to a declared function, parameter and system.
- A16 Intervention rationale: a therapeutic modulator references target, rationale, expected response and monitoring criterion.
- A21 Adverse response monitoring: modulation of a protective function is monitored as a harm channel, not only as an effect.
- A36 Reversibility awareness: an irreversible modulator, or one acting through expression or plasticity, carries a higher evidence and authority threshold.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, allosteric modulation, beta-adrenoceptor antagonists and receptor regulation (chapter and page to confirm).
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, confounding factors including rate-limiting medication (chapter and page not verified).
- S3: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section (label version and revision date to confirm).
- S4: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S5: La Rovere MT, Pinna GD and Raczak G, 2008, Baroreflex sensitivity: measurement and clinical implications, Annals of Noninvasive Electrocardiology 13(2):191 to 207.
- S6: Esmolol hydrochloride injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section (label version and revision date to confirm).
- S7: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S8: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S9: Christopoulos A and Kenakin T, 2002, G protein-coupled receptor allosterism and complexing, Pharmacological Reviews 54(2):323 to 374; page range not independently verified.
- S10: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002, P003, P007 and P018.

## 24. Known gaps and limitations
Release finding: the definition uses "target" twice with two meanings, the modulated function and the entity acted at, which a reader can easily conflate; the record splits them into two attributes and two links, and a later release should reword the definition. Second finding: the class is placed under Role while its own subclasses Activator BCSO:0532 and Inhibitor BCSO:0540 are defined by their effect on a non-receptor target's activity, which is a drive change rather than a parameter change for that target; an enzyme inhibitor is a modulator of the pathway but a blocker of the enzyme, and the hierarchy does not record which reading applies. Third: the release offers no relation for "has parameter changed", so the parameter is carried as an attribute rather than as a link.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
