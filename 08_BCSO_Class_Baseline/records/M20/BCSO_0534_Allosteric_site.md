---
id: BCSO:0534
label: Allosteric site
module: M20
parent: BCSO:0536
constraints: A01, A34, A42, A45
predicates: none
links:
  - BCSOR:001 BCSO:0529 | part of: an allosteric site is a region of a pharmacological target
  - BCSOR:120 BCSO:0533 | bound by: the allosteric modulator that occupies it
  - BCSOR:097 BCSO:0550 | coupled to: the allosteric site is conformationally coupled to the orthosteric site, which is what makes occupancy there change binding here
  - BCSOR:117 BCSO:0516 | has quality: each modulator-site pair carries an affinity
  - BCSOR:003 BCSO:0519 | an allosteric site participates in binding as the target-side partner
---
# BCSO:0534 Allosteric site

## 1. Identity
ID BCSO:0534, label Allosteric site, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0536 Binding site.
Frozen definition: "A binding site topographically distinct from the orthosteric site, through which a ligand changes orthosteric ligand affinity or efficacy."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A material entity: a region of a target, individuated structurally and functionally at once. The frozen parent Binding site BCSO:0536 fits. The definition is partly relational, because "topographically distinct from the orthosteric site" requires the orthosteric site to be identified first, so an instance cannot be asserted for a target whose orthosteric site is unknown. [authoring judgment]

## 3. Scope and distinctions
An instance is a named region of a named target: the benzodiazepine site at the alpha-gamma subunit interface of the GABA-A receptor, the cinacalcet site in the transmembrane domain of the calcium-sensing receptor, the maraviroc pocket within the CCR5 transmembrane bundle [S1, moderate] [S2, moderate].
- Orthosteric site (BCSO:0550, Tier 2): the reference, recognised by the endogenous agonist. The pair is defined against each other, so a target has at most one orthosteric site per endogenous agonist and may have several allosteric sites.
- Binding site BCSO:0536: the genus; this class adds a topographic relation and a functional consequence.
- Allosteric modulator BCSO:0533: the ligand that occupies this site, not the site itself. The commonest conflation in writing is to call the site a modulator.
- A site that binds a ligand with no consequence for orthosteric binding or transduction is a binding site but not an allosteric site under this definition, even if it is topographically distinct.
- The catalytic site of an enzyme and a regulatory site on the same enzyme stand in the same relation, so enzyme regulatory sites are instances where the catalytic site is treated as orthosteric; the definition's wording in terms of "orthosteric ligand" makes this a reading the profile must declare (see field 24).

## 4. Necessary conditions
- A located region of a target distinct from the orthosteric site. Remove the distinctness and the site is orthosteric.
- A demonstrated change in orthosteric affinity or efficacy when the region is occupied. Remove it and the region is a binding site only.
- An identified orthosteric site to be distinct from (A45).

## 5. Required attributes
- `target_ref`, `site_id`, `structural_locus` (domain, subunit interface, residues where known), `orthosteric_site_ref`, `coupling_evidence` (structural, mutational, kinetic), `known_ligands`, `alpha` and `beta` observed for each ligand-probe pair, `species` and `subtype`, `method` and `time` of determination (A02).

## 6. Connections
- is_a BCSO:0536 Binding site (frozen parent).
- part of (BCSOR:001) BCSO:0529 Pharmacological target: the site is a proper part of the target, which is why occupancy at one site can change the other.
- bound by (BCSOR:120) BCSO:0533 Allosteric modulator: the ligand class defined by acting here.
- coupled to (BCSOR:097) BCSO:0550 Orthosteric site: conformational coupling is the mechanism of the definition's "through which", and the coupling is reciprocal, so the orthosteric ligand changes modulator affinity by the same factor.
- has quality (BCSOR:117) BCSO:0516 Affinity: the modulator's affinity for this site, K_B, is separate from its cooperativity with the probe.
- participates in (BCSOR:003) BCSO:0519 Binding: the site is the target-side participant of the binding process.
- Incoming: Allosteric modulator BCSO:0533 binds it; Negative and positive allosteric modulators act here; Receptor BCSO:0635 and enzymes bear such sites.

## 7. Domain profile bindings
Not warranted: no named domain profile in this release carries structural site annotations, and the relevant identifiers are database-specific (for example UniProt residue ranges or PDB chains) rather than terminology codes, so a binding is premature. [authoring judgment]

## 8. Physiological exemplar
In the shared resuscitation case the clearest allosteric site is on the GABA-A receptor of a sedated patient: the benzodiazepine site lies at the interface between an alpha and the gamma-2 subunit, structurally separate from the two GABA sites at the beta-alpha interfaces, and midazolam bound there raises the receptor's apparent affinity for GABA [S1, moderate] [S3, high]. The adrenoceptors that carry the shock case itself illustrate the negative: noradrenaline and metoprolol both occupy the orthosteric pocket within the transmembrane bundle, which is why their interaction is competitive and surmountable rather than ceiling-limited [S3, high] [S4, high].

## 9. Failure and pathophysiology
Reasoning about sites fails in three ways. A site inferred only from a non-competitive kinetic signature may not exist as a distinct pocket, because the same signature arises from a downstream block or from a slowly dissociating orthosteric ligand, so site claims need structural or mutational support, not kinetics alone (A14) [S5, high]. Sites are subtype-specific: a modulator selective for one receptor subtype's allosteric site is often far more subtype-selective than orthosteric ligands, because allosteric pockets are less conserved than the endogenous agonist's pocket, and this is the main pharmacological attraction of the class [S5, high]. Finally, a receptor mutation in or near the site can abolish modulation while leaving endogenous signalling intact, which presents clinically as a drug that does not work in a particular patient rather than as a disease [authoring judgment].

## 10. Observables and measurement
Observable: the existence and location of the site, and the cooperativity measured through it. Procedure: saturation and competition binding showing that the modulator does not displace the orthosteric radioligand to zero; mutagenesis of candidate residues abolishing modulation but not orthosteric binding; and structural determination by crystallography or cryo-electron microscopy showing the bound modulator at a distinct pocket [S5, high] [S1, moderate]. Units: residue positions and distances in nanometres for the structural claim; dimensionless alpha and beta for the functional one. Limits: a pocket seen in one structural state may not be the state in which the modulator acts, and a site identified in one species or subtype is not thereby present in another (A45) [authoring judgment].

## 11. Temporal behaviour
The site is a persistent structural feature, present for the lifetime of the target molecule, so its time behaviour is that of target turnover rather than of a process. The functional coupling it carries operates on the timescale of conformational change, microseconds to milliseconds, which is fast relative to every clinical observation and is why modulation appears instantaneous at the bedside [S5, high]. Over days, changes in subunit composition or splice variant expression can alter which allosteric sites a tissue presents at all [S3, high].

## 12. Clinical reasoning use
Question: do these two agents compete for the same place on the target, or act at different places on it? The answer decides whether the interaction is surmountable by raising the first agent's concentration, which is a dosing decision, and whether selectivity across subtypes is likely to be better than orthosteric agents can achieve, which is an agent-choice decision [S5, high]. Ignoring the distinction leads to treating a ceiling-limited modulation as a competitive block, so that escalation is attempted where it cannot work (A56) [S5, high].

## 13. Intervention and pharmacological evidence
Allosteric sites are the structural basis for therapeutically used modulators: benzodiazepines at GABA-A, licensed and in guideline use for sedation and status epilepticus [Evidence: guideline] [S6, moderate]; maraviroc at a CCR5 transmembrane pocket, which blocks HIV envelope interaction without occupying the chemokine site and is approved on randomised evidence in CCR5-tropic HIV [Evidence: RCT] [S2, moderate]. Structural and mutational work is the evidence type that establishes a site as distinct, as against the kinetic signature that only suggests it [Evidence: mechanistic] [S5, high] [S1, moderate].

## 14. Non-biological realization
A side-channel input on a module's interface: a configuration port, a conditioning input, or an adapter insertion point that is not the main data path but whose setting changes how the main path responds. The structural analogue of the definition's "topographically distinct" is that the two inputs are separately addressable, so occupying one does not block the other. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A site is a typed slot in a target model: target = {sites: [{site_id, kind: orthosteric | allosteric, coupling: {to: site_id, alpha, beta}}]}. The functional content is the reciprocal cooperativity in the allosteric ternary complex model, in which the dissociation constants satisfy K_A(with B) = K_A/alpha and K_B(with A) = K_B/alpha, the same alpha appearing in both directions by thermodynamic necessity, and transduction is scaled by beta. The reciprocity is a testable constraint on any pair of fitted constants for the two sites [S5, high] [S7, high].

## 16. Parameters and ranges
- affinity cooperativity carried by the coupling between this site and the orthosteric site | alpha | above 1 positive, below 1 negative, 1 neutral on affinity | dimensionless | [S7, high]
- efficacy cooperativity carried by the same coupling | beta | above 1 enhances, below 1 reduces transduction | dimensionless | [S7, high]
- equilibrium dissociation constant of a modulator for this site | K_B | per modulator-site pair, in concentration units | mol/L | [S7, high]
- equilibrium dissociation constant of the orthosteric probe, the quantity alpha scales | K_D | per probe-target pair, in concentration units | mol/L | [S7, high]
- occupied fraction of this site at [B] = K_B | f_occ | 0.5 | dimensionless | [S7, high]
- number of orthosteric and allosteric sites on the pentameric GABA-A receptor of the sedation exemplar | n_sites | 2 GABA sites and 1 benzodiazepine site per receptor | count | [S1, moderate]

## 17. Computational realization
A `BindingSite` node with `kind: allosteric` and a `coupling` edge carrying alpha and beta to the named orthosteric site, inside the target record. RT03 (ontology and profile resolver) refuses an allosteric site on a target with no declared orthosteric site, because the definition is relational; RT04 (type and unit checker) keeps alpha and beta dimensionless; RT05 (semantic validator) enforces the reciprocity of alpha between the two directions and refuses a coupling asserted from kinetic evidence alone unless the evidence kind is recorded as such (A14); RT06 (event-sourced state store) versions site annotations against the structure or mutagenesis evidence they came from (A13); RT03 also refuses to reuse a site annotation across species or receptor subtypes without a mapping entitlement. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. Site identity is an input to P012 MappingEntitled, since reusing a site annotation across species, subtype or preparation is exactly a mapping claim, and to P006 EvidenceSufficient, because a site asserted on kinetic grounds alone does not meet the evidential bar that a structural or mutational demonstration sets [S8, high].

## 19. Executable check
`site_model_valid(target)` checks the site set of a target. It refuses a target in which an allosteric site is declared with no orthosteric site to be distinct from; refuses a coupling whose alpha differs between the two directions, because reciprocity is thermodynamically required; refuses an allosteric site whose only evidence kind is "kinetic" when the record asserts a structural locus; and refuses to copy a site annotation to another species or subtype without a declared mapping.

## 20. Falsifier
If a structure of the target with the modulator bound showed it occupying the orthosteric pocket, or if mutation of the orthosteric site alone abolished modulator binding while the proposed allosteric residues were intact, the site assertion is wrong. At class level: if occupancy of the asserted site produced no change in orthosteric affinity or efficacy for any probe, the region is a binding site but not an allosteric site as defined.

## 21. Competency questions
- Do these two ligands occupy the same site on this target, and can one displace the other?
- What evidence establishes this site as distinct: structure, mutagenesis or kinetics alone?
- Is the site present in this patient's receptor subtype, and does the annotation come from the same species?

## 22. Axiom bindings
- A01 Contextualized identity: a site is identified on a named target, subtype and species.
- A34 Semantic determinacy: site kind, coupling partner and cooperativity have declared value domains.
- A42 Measurement determinacy: the method that located the site is part of the record, since structural, mutational and kinetic evidence are not interchangeable.
- A45 Reference contextuality: "topographically distinct" is stated against a named orthosteric site.

## 23. Source register
- S1: Sigel E and Ernst M, 2018, The benzodiazepine binding sites of GABA-A receptors, Trends in Pharmacological Sciences 39(7):659 to 671; page range not independently verified.
- S2: Dorr P et al., 2005, Maraviroc (UK-427,857), a potent, orally bioavailable, and selective small-molecule inhibitor of chemokine receptor CCR5, Antimicrobial Agents and Chemotherapy 49(11):4721 to 4732; page range not independently verified.
- S3: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, GABA and anxiolytic drugs, and adrenergic transmission (chapter and page to confirm); not verified online in this pass.
- S4: Baker JG, 2005, The selectivity of beta-adrenoceptor antagonists at the human beta1, beta2 and beta3 adrenoceptors, British Journal of Pharmacology 144(3):317 to 322; individual constants not independently re-verified for this record.
- S5: Christopoulos A and Kenakin T, 2002, G protein-coupled receptor allosterism and complexing, Pharmacological Reviews 54(2):323 to 374.
- S6: Devlin JW et al., 2018, Clinical practice guidelines for the prevention and management of pain, agitation/sedation, delirium, immobility, and sleep disruption in adult patients in the ICU, Critical Care Medicine 46(9):e825 to e873; recommendation wording summarised from knowledge, not re-read in this pass.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P006 and P012.

## 24. Known gaps and limitations
Release finding: the parent chain places Allosteric site under Binding site BCSO:0536, whose own parent is the upper-level Entity, so the module has no way to say that a site is a part of a target other than through a BCSOR:001 link, and the part relation is therefore record-level rather than definitional. Second finding: the definition is written for receptor pharmacology ("orthosteric ligand"), yet enzyme regulatory sites and channel modulator sites stand in exactly the same relation to a catalytic or gating site; a profile must declare that the catalytic site plays the orthosteric role, or a later release should generalise the wording to "reference site". Third finding: the definition requires the site to change affinity or efficacy, so a pocket occupied by a ligand with no cooperativity is excluded, even though such sites are discovered and annotated as allosteric in structural practice before any cooperativity is measured. Wanted link: BCSOR:005 BCSO:0558 Allosteric cooperativity, Tier 3, the quality realized in this coupling. Relation wanted: a "conformationally coupled to, with cooperativity" relation; BCSOR:097 coupled to is used here but is generic and carries no place for alpha and beta.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
