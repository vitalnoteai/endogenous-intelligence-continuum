---
id: BCSO:0529
label: Pharmacological target
module: M20
parent: BCSO:0139
constraints: A01, A16, A34, A53
predicates: none
links:
  - BCSOR:120 BCSO:0523 | bound by: a ligand associates with this target at a defined site
  - BCSOR:110 BCSO:0635 | role of: a receptor is one kind of entity that bears the pharmacological-target role
  - BCSOR:122 BCSO:0526 | site of action of: a modulator's effect is initiated by its interaction with this target
  - BCSOR:112 BCSO:0438 | tested by: target engagement evidence tests whether the agent reached and acted on it
  - BCSOR:018 BCSO:0531 | constrained by: selectivity decides how exclusively this target is the one acted on
---
# BCSO:0529 Pharmacological target

## 1. Identity
ID BCSO:0529, label Pharmacological target, module M20 Pharmacodynamics & Modulation, RC-3.0 parent BCSO:0139 Intervention target.
RC-3.0 definition: "The specific entity whose interaction with a modulator initiates the modulator's effect, such as a receptor, enzyme, ion channel or transporter."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A role borne by a material entity, usually a macromolecule, in relation to a modulator. Parent Intervention target BCSO:0139 covers "the component, process, mechanism, variable, behavior, or constraint that an intervention is aimed at"; this class narrows it to the molecular locus where the effect chain starts, which is a different thing from the variable the clinician wants to change. [authoring judgment]

## 3. Scope and distinctions
An instance is a named molecular entity acted on by a named agent: the alpha-1 adrenoceptor for noradrenaline's vascular action, the beta-1 adrenoceptor for metoprolol, cyclooxygenase for aspirin, the sodium-potassium ATPase for digoxin.
- Intervention target BCSO:0139, the parent: in a bleeding patient the intervention target may be "circulating volume" or "the bleeding vessel", neither of which is a molecular entity. Keeping the two apart is what makes on- and off-target reasoning possible: the target touched is not the variable aimed at [S1, high].
- Receptor BCSO:0635: an entity kind that commonly bears this role; enzymes, channels, transporters and structural proteins bear it too, and a receptor in a system nobody is drugging bears no such role.
- Binding site (BCSO:0536, Tier 2): the region of the target where association happens. Binding is at a site; the target is the whole entity.
- Mechanism of action BCSO:0524: names this target and the type of action on it; the target alone is not a mechanism.
- Target engagement BCSO:0438: the evidence that this target was reached, not the target.

## 4. Necessary conditions
- A specific, nameable entity, resolvable to a protein, complex or other defined molecular object. "The sympathetic nervous system" is not a pharmacological target.
- An interaction with a modulator that initiates the effect. Remove the initiating role and the entity is merely present.
- A declared system and scale, since a target in a cell line is not thereby the target in an organ (A53).

## 5. Required attributes
- `entity_ref` (gene product, complex or structure), `target_class` (receptor, enzyme, channel, transporter, structural, nucleic acid), `site_refs[]`, `tissue_distribution`, `expression_state` (may change with disease or prior drug exposure), `modulators[]` with affinity and efficacy, `system_ref`, `scale` (A53).

## 6. Connections
- is_a BCSO:0139 Intervention target (release parent).
- bound by (BCSOR:120) BCSO:0523 Ligand: the target is the partner of the ligand in binding.
- role of (BCSOR:110) BCSO:0635 Receptor: receptors are the paradigm bearers of the role, which the definition lists first.
- site of action of (BCSOR:122) BCSO:0526 Modulator: the modulator's effect begins here, which is what distinguishes this class from the variable being aimed at.
- tested by (BCSOR:112) BCSO:0438 Target engagement: engagement evidence is the test of whether the agent reached this target in this patient.
- constrained by (BCSOR:018) BCSO:0531 Selectivity: at a given concentration, how much of the agent's action runs through this target rather than another.
- Incoming: Ligand BCSO:0523 and Agonist BCSO:0517 bind it; Mechanism of action BCSO:0524 names it; Off-target effect BCSO:0527 is defined by action at a target other than this one.

## 7. Domain profile bindings
A clean external match exists for the entity that bears the role, not for the role: a pharmacology domain profile may bind `entity_ref` to an IUPHAR/BPS Guide to Pharmacology target identifier or to a UniProt accession, and the target class vocabulary to the same source's target families [S2, moderate]. The role assertion itself, which ties the entity to a modulator and a system, has no external code. [authoring judgment]

## 8. Physiological exemplar
Noradrenaline in shock has at least two pharmacological targets in one patient: the alpha-1 adrenoceptor on vascular smooth muscle, where its action raises systemic vascular resistance, and the beta-1 adrenoceptor on cardiac myocytes, where it adds inotropy and chronotropy [S1, high] [S3, moderate]. The intervention target, in the sense of the parent class, is tissue perfusion with a mean arterial pressure of 65 mmHg as the titration variable [S4, high]. Those are different objects, and the gap between them is where off-target and on-target-but-unwanted effects live: alpha-1 agonism also constricts splanchnic and renal beds.

## 9. Failure and pathophysiology
The target population changes. Sustained agonist exposure downregulates receptors, so the same agent at the same exposure engages fewer targets, which is one mechanism of vasopressor tachyphylaxis [S1, high]. Chronic antagonism upregulates them, which is the substrate for withdrawal rebound [S1, high]. Irreversible binders remove targets until resynthesis. Reasoning failures: naming a physiological variable as the pharmacological target, which makes selectivity unanalysable; and assuming a target identified in vitro is the one that mediates the clinical effect, which is the question target engagement evidence exists to settle [S5, moderate].

## 10. Observables and measurement
Target presence and quantity: receptor density Bmax (sites per cell, or fmol per mg protein), expression by transcript or protein assay, tissue distribution by imaging or histology. Engagement: occupancy imaging, downstream biomarker displacement, or ex vivo activity assay [S2, moderate] [S5, moderate]. Limits: in a shocked patient none of these is measurable at the bedside, so the target is asserted from pharmacology and the engagement is inferred from response, which is exactly the inference target engagement evidence is meant to replace [authoring judgment].

## 11. Temporal behaviour
Target populations turn over on the time scale of protein synthesis and degradation: minutes to hours for phosphorylation-driven functional changes, hours for internalisation, days for transcriptional downregulation and upregulation [S1, high]. For irreversible antagonism, the recovery time of the effect equals the resynthesis time of the target, not the clearance time of the agent [S1, high].

## 12. Clinical reasoning use
Question: what exactly is this drug touching, and what else does that entity do elsewhere in the body? The answer generates the predictable adverse effects of the mechanism, separates them from poor selectivity, and tells you what evidence would show the drug reached its mark. Ignoring the class collapses "the drug did not work" into one undifferentiated failure, where it should split into exposure, engagement, and mechanism (Failure attribution BCSO:0436) [S5, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Naming the target is a requirement, not a nicety: a mechanism-targeted intervention must reference a target and rationale, and in pharmacology the rationale is a target-level claim [Evidence: expert consensus] [S6, high]. Target engagement measurement is now routine in development because exposure-adequate, engagement-negative results change the interpretation of a failed trial from "mechanism wrong" to "drug inadequate" [Evidence: expert consensus] [S5, moderate]. For noradrenaline the target-level account (alpha-1 vasoconstriction with beta-1 inotropy) is textbook mechanism rather than trial evidence [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
The specific parameter block, feature direction, attention head or API endpoint an intervention acts on directly, as distinct from the behaviour the intervention is meant to change. Editing a feature is acting at a target; reducing a behaviour is the aim. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
The target enters the model as the site population R_total with its distribution across compartments, so response in the operational model is E = Emax·tau·[A]/(KA + [A](1 + tau)) with tau proportional to R_total: halving the available targets halves tau, which shifts EC50 rightward by the factor (1 + tau)/(1 + tau/2) and depresses Emax only once tau falls to order 1. That asymmetry is the formal content of receptor reserve and explains why progressive target loss first changes sensitivity and only later the ceiling [S7, high] [S8, high].

## 16. Parameters and ranges
- total target population in the declared compartment | R_total | preparation- and tissue-specific | fmol per mg protein, or sites per cell | [S2, moderate]
- efficacy parameter proportional to target number | tau | tau = R_total/K_E | dimensionless | [S7, high]
- fraction of targets that must be lost before E_max falls, in a high-reserve system | f_loss,crit | approximately 1 - 1/tau | dimensionless | [S7, high]
- target resynthesis time constant governing recovery after irreversible block | t_resynth | hours to days, target-specific | h | [S1, high]
- mean arterial pressure target distinguishing the intervention target from the pharmacological target | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
A `PharmacologicalTarget` record `{entity_ref, external_id, target_class, sites[], tissue_distribution, R_total_estimate, system_ref, scale}`, referenced by ligand edges, mechanism-of-action records and off-target effect records. RT03 (ontology and profile resolver) resolves the entity to its external identifier so that two agents acting at the same target are recognised as interacting; RT05 (semantic validator) refuses a pharmacological-target assertion whose entity is a physiological variable rather than a molecular entity, and refuses an intervention whose only declared target is a variable when its rationale is molecular (A16); RT09 (assurance kernel) uses shared-target detection to flag pharmacodynamic interactions before an action proceeds; RT11 (monitor) tracks engagement evidence against response. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. It is the target argument of P018 MechanismMatched: the text inherited from RC-2.2 requires the intervention target and rationale to be linked to a maintained mechanism, and in pharmacology that link is the target-plus-action-type statement [S9, high]. It also feeds P007 ActionAdmissible, because two agents sharing a target is a precondition-and-interaction fact the kernel must see.

## 19. Executable check
`target_valid(record)` requires a resolvable molecular entity, a target class, at least one site and a declared system. It refuses a record whose entity resolves to a physiological variable, a tissue or a syndrome; refuses to treat an in vitro target as the clinical target without an engagement or inference declaration; and refuses to merge two agents' targets as identical unless their external identifiers match.

## 20. Falsifier
If the effect attributed to an agent persisted unchanged when the named target was absent (genetic knockout, complete irreversible blockade, or a species lacking the target), the named entity is not where the effect is initiated. Conversely, if engagement of the named target was demonstrated at the clinical exposure while the effect was absent, the target is engaged but the mechanism linking it to the aimed-at variable is wrong.

## 21. Competency questions
- Which molecular entity does this agent act at, and where else in the body is that entity expressed?
- Is there evidence that the agent engaged this target in this patient, as distinct from evidence that the patient improved?
- If the response is inadequate, is the target population intact?

## 22. Axiom bindings
- A01 Contextualized identity: the target role is asserted relative to a declared modulator and system.
- A16 Intervention rationale: a mechanism-targeted intervention must name this target as part of its rationale.
- A34 Semantic determinacy: the record needs a resolvable identifier and declared value domains for validation.
- A53 Scale binding: a target identified at cell scale is not automatically the mediating target at organ or system scale.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, drug targets, adrenergic transmission and receptor regulation (chapter and page to confirm).
- S2: IUPHAR/BPS Guide to PHARMACOLOGY, target families and target identifiers, guidetopharmacology.org; used as the identifier source, individual records not re-verified here.
- S3: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section (label version and revision date to confirm).
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and drug development chapters (edition and page to confirm).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, A_constraints_v3.0.csv, A16 Intervention rationale.
- S7: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S8: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Research 3:21 to 55; page range not independently verified.
- S9: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007 and P018.

## 24. Known gaps and limitations
Release finding: the definition says the target is the entity whose interaction with a modulator initiates the effect, which makes the role modulator-relative, while the parent Intervention target BCSO:0139 is intervention-relative; a profile must therefore hold both a pharmacological target and an intervention target for the same action and must not let one stand for the other. The definition's phrase "such as a receptor, enzyme, ion channel or transporter" leaves nucleic acids, structural proteins and physicochemical targets (osmotic agents, chelators, buffers) unlisted, and chemical antagonists that act on the agent rather than on the system have no target at all in this sense. Wanted links: BCSOR:001 BCSO:0536 Binding site, Tier 2; BCSOR:117 BCSO:0557 Receptor reserve, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
