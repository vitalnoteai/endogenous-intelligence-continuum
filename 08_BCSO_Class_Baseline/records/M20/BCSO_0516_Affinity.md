---
id: BCSO:0516
label: Affinity
module: M20
parent: Disposition
constraints: A01, A34, A43, A45
predicates: none
links:
  - BCSOR:005 BCSO:0519 | affinity is realized in binding: it shows itself only when ligand and target associate
  - BCSOR:025 BCSO:0530 | affinity contributes to potency, together with efficacy and system amplification
  - BCSOR:025 BCSO:0531 | a ratio of affinities across targets is one expression of selectivity
  - BCSOR:077 BCSO:0240 | affinity is reported as an equilibrium dissociation constant, a quantity kind with concentration units
---
# BCSO:0516 Affinity

## 1. Identity
ID BCSO:0516, label Affinity, module M20 Pharmacodynamics & Modulation, frozen parent Disposition.
Frozen definition: "The disposition of a ligand-target pair measuring strength of binding, quantified by the equilibrium dissociation constant KD or association constant KA (IUPHAR)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A disposition, and specifically a relational one: it belongs to a ligand-target pair under stated conditions (temperature, ionic strength, membrane or soluble preparation), not to the ligand alone. Parent Disposition fits, with the caveat that BCSO's other dispositions are borne by one entity. [authoring judgment]

## 3. Scope and distinctions
An instance is the binding strength of one named ligand at one named site on one named target, expressed as KD (molar) or its negative logarithm pKD. Noradrenaline at the human alpha-1A adrenoceptor is one instance; noradrenaline at beta-1 is another.
- Efficacy BCSO:0521: what binding does once it has happened. A neutral antagonist can have high affinity and zero efficacy, which is the first distinction of receptor theory [S1, high].
- Potency BCSO:0530: affinity measured through a response, inflated by system amplification. EC50 is not KD unless there is no receptor reserve [S2, high].
- Selectivity BCSO:0531: a ratio across targets, not a value at one target.
- Binding BCSO:0519: the process; affinity is the disposition that sets its equilibrium position.
- Avidity (not a BCSO class): the combined strength of multivalent attachment; affinity is per site.

## 4. Necessary conditions
- A named ligand and a named target site. Remove either and no KD is defined.
- Reversible association, so that an equilibrium constant exists. For a covalent, effectively irreversible interaction, affinity is replaced by rate constants.
- Declared assay conditions. Remove them and the number is not comparable (A45).

## 5. Required attributes
- `ligand_ref`, `target_ref`, `site_ref` (orthosteric or allosteric), `K_D` with unit (mol/L) or `pK_D`, `method` (radioligand saturation, competition, SPR, functional estimate), `conditions` (temperature, buffer, preparation, species), `time` of determination (A02), and whether the value is an estimate from a functional assay rather than direct binding.

## 6. Connections
- is_a Disposition (upper level, not one of the 300).
- realized in (BCSOR:005) BCSO:0519 Binding: affinity is only observable in association and dissociation.
- contributes to (BCSOR:025) BCSO:0530 Potency: lower KD shifts the concentration-response curve leftward, other things equal.
- contributes to (BCSOR:025) BCSO:0531 Selectivity: the affinity ratio between an intended and an unintended target is one standard selectivity measure.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: KD is a concentration; pKD is dimensionless, so comparisons need unit discipline (A43).
- Incoming: Ligand BCSO:0523 and Receptor BCSO:0635 are the pair members; Concentration-response relationship BCSO:0520 is positioned partly by it.

## 7. Domain profile bindings
Not warranted: affinity constants live in pharmacology databases keyed by ligand and target pairs, not in SNOMED CT, LOINC or UBERON, so no clean external code exists for the disposition itself. [authoring judgment]

## 8. Physiological exemplar
Noradrenaline acting at vascular alpha-1 adrenoceptors and cardiac beta-1 adrenoceptors in a patient in septic shock: it has appreciable affinity for both families, which is why an infusion raises vascular tone and also adds some inotropy and chronotropy [S1, high] [S3, moderate]. Published binding constants for catecholamines at cloned human adrenoceptors sit in the high nanomolar to low micromolar range, with wide variation by subtype, assay and coupling state; specific values should be read from the IUPHAR/BPS database rather than quoted here [S4, low].

## 9. Failure and pathophysiology
Affinity itself does not fail, but reasoning with it does. Two common errors: reading a low KD as a strong effect (affinity without efficacy gives blockade, not activation) and reading an in vitro KD as the concentration needed at the bedside, ignoring protein binding, local concentration and receptor reserve [S1, high] [S2, high]. Receptor regulation changes the effective pair: after prolonged agonist exposure, receptor number and coupling fall, so the same KD yields less response (desensitization BCSO:0328) [S1, high].

## 10. Observables and measurement
Observable: equilibrium dissociation constant. Unit: mol/L, usually nmol/L, or pKD (dimensionless, -log10 of KD in mol/L). Procedures: radioligand saturation binding (direct KD), competition binding with the Cheng-Prusoff correction (Ki), surface plasmon resonance (kon, koff, KD = koff/kon), or functional estimation by the Furchgott irreversible-antagonist method [S2, high] [S5, moderate]. Limits: values vary by preparation and species; a single-digit difference in pKD is within the noise of between-laboratory comparison [S4, low].

## 11. Temporal behaviour
Affinity is an equilibrium property, and reaching equilibrium takes time: association and dissociation half-times range from milliseconds to hours. For a short infusion the kinetic constants, not KD, govern onset and offset; for noradrenaline the clinically visible onset and offset are measured in minutes and are dominated by its plasma half-life of about 2 to 3 minutes rather than by receptor kinetics [S3, moderate] [authoring judgment].

## 12. Clinical reasoning use
Question: at the concentration this patient is actually exposed to, is the target engaged at all? Affinity, with exposure, answers it; it does not say what engagement produces. Ignoring the class leads to the error of inferring that a drug "works on" a receptor without asking whether the achievable concentration approaches KD, and to the error of predicting a stronger effect from a tighter binder. [authoring judgment]

## 13. Intervention and pharmacological evidence
Affinity underpins class-level prediction: drugs are grouped by the targets they bind with meaningful affinity at clinical concentrations [Evidence: mechanistic] [S1, high]. Competitive antagonist affinity estimated by Schild analysis (pA2) is the reference method for assigning a receptor to a tissue response, and the estimate is independent of the agonist used [Evidence: mechanistic] [S5, moderate].

## 14. Non-biological realization
The match score between a query and a key in an attention layer, or between an input signature and an interface: a score function fixes how strongly a given input engages a given slot, while what the slot then does is a separate matter. Mapping kind: heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
For reversible bimolecular binding L + R ⇌ LR, KD = [L][R]/[LR] = koff/kon and KA = 1/KD. At equilibrium the occupied fraction is f_occ = [L]/([L] + KD), the Langmuir isotherm, so f_occ = 0.5 when [L] = KD. In competition experiments, Ki = IC50/(1 + [L*]/KD*) for a labelled ligand L* (Cheng-Prusoff). pKD = -log10(KD/(1 mol/L)) [S2, high].

## 16. Parameters and ranges
- equilibrium dissociation constant | K_D | assay-specific; reported per ligand-target pair in mol/L | mol/L | [S2, high]
- association constant | K_A | 1/K_D | L/mol | [S2, high]
- negative log dissociation constant | pK_D | typically 4 to 11 for drug-target pairs of interest | dimensionless | [S2, high]
- occupied fraction at [L] = K_D | f_occ | 0.5 | dimensionless | [S2, high]
- catecholamine affinity at human adrenoceptor subtypes | K_D(NA) | high nanomolar to low micromolar, subtype and assay dependent; read per subtype from IUPHAR/BPS | mol/L | [S4, low]
- noradrenaline plasma half-life, context for kinetic versus equilibrium reasoning | t_half_NA | about 2 to 3 | min | [S3, moderate]

## 17. Computational realization
An `Affinity` record `{ligand_ref, target_ref, site, K_D, unit, method, conditions, species, source_ref, confidence}`, stored once per pair and reused. RT03 (ontology and profile resolver) resolves the ligand and target identifiers; RT04 (type and unit checker) enforces concentration units and refuses a bare number or a pKD compared with a KD (A43); RT05 (semantic validator) rejects an affinity asserted without assay conditions (A45) and marks a functionally estimated KD as such; RT07 uses it with exposure to compute predicted occupancy for the modulation chain. Affinity is an input parameter to the occupancy block, never an output of the runtime's own fitting unless a provenance record says so. [authoring judgment]

## 18. Predicate roles
No frozen UBSRL predicate names this class. It feeds P018 MechanismMatched indirectly: a mechanism hypothesis that names a target is only credible if the agent binds that target at achievable concentrations, which is an affinity-and-exposure claim [S6, high]. It also feeds P006 EvidenceSufficient when the evidence in question is an affinity value of uncertain provenance.

## 19. Executable check
`affinity_valid(record)` checks that ligand, target, site, value, unit, method and conditions are present and that the value is positive and in concentration units. It refuses a record whose unit is missing or whose pKD is stored in the KD field, refuses to compare two affinities measured by different methods without flagging the comparison, and refuses to convert an IC50 to a Ki without the labelled-ligand concentration and its KD.

## 20. Falsifier
If, for a series of ligands at one target measured in one system with no receptor reserve, rank order of KD bore no relation to rank order of the concentration needed for half-maximal occupancy, the class as defined would be wrong. A weaker falsifier available clinically: if raising exposure far above the stated KD produced no evidence of target engagement BCSO:0438, the asserted affinity does not describe this system.

## 21. Competency questions
- At this patient's achievable concentration, what fraction of the target is predicted to be occupied?
- Is this agent's action at a second target plausible at clinical concentrations, or only at concentrations never reached?
- Is the quoted number a binding constant or a functional potency, and under what conditions was it obtained?

## 22. Axiom bindings
- A01 Contextualized identity: an affinity claim inherits the preparation, species and assay context in which it holds.
- A34 Semantic determinacy: KD needs a declared unit and value domain for deterministic validation.
- A43 Unit compatibility: KD, Ki, IC50 and pKD are not interchangeable without declared conversion.
- A45 Reference contextuality: the comparison baseline for an affinity value is the assay and preparation, which must be named.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act and on adrenergic transmission (chapter and page to confirm).
- S2: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S3: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; dosage and administration and clinical pharmacology sections (label version and revision date to confirm).
- S4: IUPHAR/BPS Guide to PHARMACOLOGY, adrenoceptor family pages, guidetopharmacology.org; individual subtype constants not independently verified for this record.
- S5: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S6: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P006 and P018.

## 24. Known gaps and limitations
Release finding: the frozen parent Disposition is borne by a single entity in the rest of BCSO, while affinity is a property of a pair; either the parent needs a relational-disposition sibling or the record must carry the pair explicitly, as this one does. The definition names KD and KA but not the kinetic constants kon and koff, which govern behaviour for short exposures and for slowly dissociating ligands; a later release should either widen the definition or add a kinetics class. No numeric affinity for noradrenaline is asserted here because the published subtype values vary too widely by assay to quote a single figure at the confidence this register demands. Wanted link: BCSOR:117 BCSO:0548 Occupancy, Tier 2, and BCSOR:018 BCSO:0536 Binding site, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
