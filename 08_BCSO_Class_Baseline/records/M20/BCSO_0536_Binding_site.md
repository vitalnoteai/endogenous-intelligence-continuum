---
id: BCSO:0536
label: Binding site
module: M20
parent: Entity
constraints: A01, A34, A42, A45
predicates: none
links:
  - BCSOR:001 BCSO:0529 | part of: a binding site is a region of a pharmacological target
  - BCSOR:001 BCSO:0635 | part of: a receptor bears one or more binding sites as proper parts
  - BCSOR:120 BCSO:0523 | bound by: the ligand that forms a complex here
  - BCSOR:003 BCSO:0519 | a binding site participates in binding as the target-side partner
  - BCSOR:117 BCSO:0516 | has quality: each ligand-site pair carries an affinity
---
# BCSO:0536 Binding site

## 1. Identity
ID BCSO:0536, label Binding site, module M20 Pharmacodynamics & Modulation, frozen parent Entity.
Frozen definition: "A region of a target at which a ligand forms a specific complex."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A material entity: a located region of a larger entity, individuated by what binds there. The frozen parent Entity fits but is very general; the natural parent inside the frozen 300 would be a part-of-target class, which does not exist, so the part relation is carried by links. [authoring judgment]

## 3. Scope and distinctions
An instance is a named region of a named target: the catecholamine pocket of the human alpha-1A adrenoceptor, the ATP site of a kinase, the GABA sites at the beta-alpha subunit interfaces of GABA-A [S1, high] [S2, moderate].
- Allosteric site BCSO:0534 and Orthosteric site (BCSO:0550, Tier 2): the two subclasses defined by topographic and functional relation to the endogenous agonist's site. This class is their genus and also covers sites that are neither, such as a cryptic pocket with no known cooperativity.
- Pharmacological target BCSO:0529: the whole whose region this is. A target is not a site, and a drug-target interaction record that names only the target cannot say whether two agents compete.
- Binding BCSO:0519: the process that occurs at the site.
- Affinity BCSO:0516: the disposition of a ligand-site pair, not a property of the site alone.
- A non-specific adsorption surface is not an instance: the definition requires a specific complex, which is what separates a site from a region to which a lipophilic agent partitions.

## 4. Necessary conditions
- Location within or on a target. Remove it and there is no site, only a soluble partner.
- Formation of a specific complex with at least one ligand, in the sense of saturable, structurally determined association. Remove the specificity and the region is not a site under this definition.
- Identifiability, so that two agents can be asserted to share or not share it (A45).

## 5. Required attributes
- `target_ref`, `site_id`, `kind` (orthosteric, allosteric, catalytic, unclassified), `structural_locus` (domain, subunit interface, residues where known), `species` and `subtype`, `known_ligands` with K_D each, `evidence_kind` (structural, mutational, competition-binding, inferred), `method` and `time` of determination (A02).

## 6. Connections
- is_a Entity (upper level, not one of the 300).
- part of (BCSOR:001) BCSO:0529 Pharmacological target: the site is a proper part of the target, which is the relation that lets a profile say two ligands act on the same target at different places.
- part of (BCSOR:001) BCSO:0635 Receptor: receptors are the commonest site-bearing entities in this module, and a receptor usually bears several.
- bound by (BCSOR:120) BCSO:0523 Ligand: the class on the other side of the relation that defines the site.
- participates in (BCSOR:003) BCSO:0519 Binding: the site is the target-side participant; the ligand is the other.
- has quality (BCSOR:117) BCSO:0516 Affinity: affinity is reported per ligand-site pair, so a target-level affinity without a site is underspecified.
- Incoming: Allosteric site BCSO:0534 and Orthosteric site BCSO:0550 are its subclasses; Competitive antagonism BCSO:0537 is defined by two ligands sharing one site; Occupancy BCSO:0548 is the fraction of a site population bound.

## 7. Domain profile bindings
Not warranted: site-level annotation lives in structural and pharmacology databases keyed by sequence position rather than in the terminology systems that this release's domain profiles name, so no clean external code exists. [authoring judgment]

## 8. Physiological exemplar
In the shared shock case the decisive site is the catecholamine pocket of the vascular alpha-1 adrenoceptor and the equivalent pocket on the cardiac beta-1 adrenoceptor. Noradrenaline occupies both, and metoprolol occupies the beta-1 pocket, which is why their interaction in a beta-blocked bleeding patient is competition at one site: raising the noradrenaline concentration displaces the blocker and restores the response, within the limits of what the patient's receptors and myocardium can do [S1, high] [S3, high]. Vasopressin's site is on a different receptor altogether, V1a, which is why adding it is not competition but a second pathway to the same output, and why guidelines recommend adding it rather than escalating noradrenaline without limit [S4, high].

## 9. Failure and pathophysiology
Reasoning fails when the site is left out. Two agents recorded only against a target cannot be classed as competitive or not, so surmountability is unknown and dosing advice is guesswork (A34) [S5, high]. Sites also vary biologically: receptor subtypes and species differ at the pocket, so an affinity annotated for one is not valid for another, and mutations at a site can abolish drug binding while leaving endogenous signalling intact [S5, high] [authoring judgment]. In disease, a site can be occupied by something not under therapeutic control, as when an endogenous ligand surges in shock and competes with an administered agent for the same pocket [S1, high].

## 10. Observables and measurement
Observable: the existence and identity of the site, and the affinity of each ligand for it. Procedure: saturation radioligand binding for site density (B_max) and affinity, competition binding to establish whether two ligands share a site, mutagenesis to localise it, and structural determination to see it [S6, high] [S2, moderate]. Units: site density in fmol per mg protein or sites per cell; affinity in mol/L; residue positions dimensionless. Limits: competition binding shows mutual exclusion, which is consistent with a shared site but also with negative allosteric interaction of sufficient magnitude, so site sharing is inferred rather than observed unless there is structural support (A14) [S5, high].

## 11. Temporal behaviour
The site persists as long as the target molecule does, so its lifetime is set by target synthesis and degradation, hours to days for most receptors. Occupancy at the site changes on the timescale of association and dissociation, milliseconds to minutes, so a profile must distinguish site existence, which is slow, from site occupancy, which is fast [S6, high]. Receptor regulation changes site density over hours to days, which is how desensitization BCSO:0328 appears at the site level [S1, high].

## 12. Clinical reasoning use
Question: do these two agents act at the same place on the target, and is their interaction therefore surmountable? This is the question that decides whether raising a vasopressor dose can overcome a beta-blocker, and whether two agents can be combined for additive effect or will simply contend [S1, high] [S3, high]. The error from ignoring sites is treating all interactions at a target as the same kind, which produces both futile escalation against an insurmountable block and unnecessary agent switching where escalation would have worked.

## 13. Intervention and pharmacological evidence
Guideline practice in septic shock, where a second vasopressor acting at a different receptor is added rather than the first escalated indefinitely, is a site-level and target-level argument made at the bedside [Evidence: guideline] [S4, high]. Trauma guidance notes that patients on rate-limiting drugs do not mount the expected heart-rate response, which at the site level is competition at the beta-1 pocket between the blocker and surging endogenous catecholamines [Evidence: guideline] [S7, high]. Competition binding and structural work are the mechanistic evidence that establishes site sharing [Evidence: mechanistic] [S6, high] [S2, moderate].

## 14. Non-biological realization
An address, slot or parameter position on an interface that inputs can occupy: a named argument, a hook registration slot or a routing key. The transferable property is exclusivity, since two values cannot occupy one slot, and this is exactly what makes contention at a slot surmountable by priority while contention across different slots is not contention at all. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A site is the unit over which occupancy is defined. For a single ligand at equilibrium, f_occ = [L]/(K_D + [L]), and the bound concentration is B = B_max·[L]/(K_D + [L]) with B_max the site density. For two ligands sharing one site, f_A = ([A]/K_A)/(1 + [A]/K_A + [B]/K_B), which is the formal content of "the same site": the two concentration terms appear in one denominator. For ligands at distinct coupled sites the ternary complex form with a cooperativity factor applies instead, and the two forms are experimentally distinguishable, which is why the site structure of a target is part of its model rather than an annotation [S6, high] [S5, high].

## 16. Parameters and ranges
- equilibrium dissociation constant of a ligand for this site | K_D | per ligand-site pair, in concentration units | mol/L | [S6, high]
- equilibrium dissociation constant of a competing antagonist for the same site | K_B | per antagonist-site pair, in concentration units | mol/L | [S6, high]
- site density in a preparation | B_max | preparation-specific; commonly tens to hundreds of fmol per mg membrane protein | fmol/mg protein | [S6, high]
- occupied fraction of the site population at [L] = K_D | f_occ | 0.5 | dimensionless | [S6, high]
- number of sites per receptor molecule in the GABA-A example | n_sites | 2 GABA sites and 1 benzodiazepine site per pentamer | count | [S2, moderate]
- mean arterial pressure target at which the competition between an infused agonist and a blocker at the beta-1 pocket is judged in the shock case | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
A `BindingSite` node `{target_ref, site_id, kind, structural_locus, species, subtype, evidence_kind}` with a ligand-affinity table, held inside the target record so that every affinity and every occupancy computation resolves to a site rather than to a target. RT03 (ontology and profile resolver) resolves site references and refuses an affinity asserted at target level when the target has more than one known site; RT04 (type and unit checker) keeps site density and affinity units apart; RT05 (semantic validator) refuses to apply the shared-site competition formula to two ligands not recorded at the same site, and refuses a site-sharing claim whose evidence kind is "inferred" when the record also asserts a structural locus; RT06 (event-sourced state store) versions site annotations with their evidence; RT09 (assurance kernel) uses site sharing to decide whether an interaction is surmountable before a dose escalation is proposed. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. Site identity is a precondition for P007 ActionAdmissible where the planned action is escalation against a blocker, since admissibility depends on surmountability, which depends on whether the two agents share a site; and for P012 MappingEntitled, because site annotations carried across species or receptor subtypes are mapping claims [S8, high].

## 19. Executable check
`site_resolve(target_ref, ligand_ref)` returns the site an affinity belongs to and the competition structure for a pair of ligands. It refuses to return a shared-site competition model for two ligands whose sites are not both recorded; refuses an affinity with no site when the target carries several sites; refuses to reuse a site annotation across species or subtypes without a declared mapping; and refuses to score an interaction as surmountable when the site relationship is unknown.

## 20. Falsifier
If a ligand recorded as binding a given site were shown, by structure or by mutagenesis of the asserted residues, to bind elsewhere on the target, the site assertion is wrong. At class level: if saturable, structurally specific binding of a ligand to a target occurred with no identifiable region responsible, the notion of a site as a located region would not do the work the definition assigns it.

## 21. Competency questions
- Do these two agents occupy the same site on this target, and is their interaction therefore surmountable?
- How many sites does this target present, and which one does the recorded affinity belong to?
- Does the site annotation come from the same species and receptor subtype as the patient's target?

## 22. Axiom bindings
- A01 Contextualized identity: a site is identified on a named target, subtype and species.
- A34 Semantic determinacy: site kind, locus and evidence kind have declared value domains.
- A42 Measurement determinacy: the method that identified the site, and distinguished it from a coupled one, is part of the record.
- A45 Reference contextuality: affinity and site density are reported against a named preparation and radioligand.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act and adrenergic transmission (chapter and page to confirm); not verified online in this pass.
- S2: Sigel E and Ernst M, 2018, The benzodiazepine binding sites of GABA-A receptors, Trends in Pharmacological Sciences 39(7):659 to 671; page range not independently verified.
- S3: Baker JG, 2005, The selectivity of beta-adrenoceptor antagonists at the human beta1, beta2 and beta3 adrenoceptors, British Journal of Pharmacology 144(3):317 to 322; individual constants not independently re-verified for this record.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Christopoulos A and Kenakin T, 2002, G protein-coupled receptor allosterism and complexing, Pharmacological Reviews 54(2):323 to 374.
- S6: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S7: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, confounding factors including rate-limiting medication (chapter and page not verified); not verified online in this pass.
- S8: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P007 and P012.

## 24. Known gaps and limitations
Release finding: the parent is the upper-level Entity, so nothing in the class hierarchy says that a site is part of a target; the part relation exists only as a record link, and a profile that drops links loses the containment. A later release should either place Binding site under a part-of-target class or make the target reference a definitional attribute. Second finding: the definition's "a target" leaves open whether a site on a multi-subunit assembly belongs to the assembly or to a subunit interface, and the GABA-A benzodiazepine site, which exists only at an interface, is the awkward case. Third finding: the class covers catalytic sites of enzymes under the same wording, but Orthosteric site BCSO:0550 is defined by the endogenous agonist, so enzyme catalytic sites have no subclass and must stay unclassified in the `kind` attribute. Wanted link: BCSOR:117 BCSO:0548 Occupancy, Tier 2, since occupancy is the quality of a site population rather than of the target; it is in scope and is better stated from the Occupancy record, which another agent writes, so it is named here rather than duplicated.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
