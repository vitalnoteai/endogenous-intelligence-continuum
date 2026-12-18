---
id: BCSO:0550
label: Orthosteric site
module: M20
parent: BCSO:0536
constraints: A01, A34, A45, A53
predicates: none
links:
  - BCSOR:001 BCSO:0635 | part of: the orthosteric site is a region of the receptor, not a separate entity
  - BCSOR:120 BCSO:0522 | bound by: the site is defined by the endogenous agonist that recognises it
  - BCSOR:122 BCSO:0517 | site of action of: a full or partial agonist initiates its effect here
  - BCSOR:097 BCSO:0534 | coupled to: orthosteric and allosteric sites are conformationally coupled, which is what makes modulation possible
  - BCSOR:018 BCSO:0537 | constrained by: two ligands at this one site compete, which is what makes competitive antagonism surmountable
---
# BCSO:0550 Orthosteric site

## 1. Identity
ID BCSO:0550, label Orthosteric site, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0536 Binding site.
Frozen definition: "The binding site of a target recognised by its endogenous agonist."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A material region of a target, individuated functionally rather than structurally: what makes a site orthosteric is not its shape but the fact that the endogenous agonist recognises it. The frozen parent Binding site BCSO:0536 fits, and the subclass adds exactly one criterion, the identity of the ligand that defines it. [authoring judgment]

## 3. Scope and distinctions
An instance is one site on one target: the catecholamine-binding pocket of the alpha-1 adrenoceptor, formed within the transmembrane helices and recognised by noradrenaline and adrenaline; the GABA site at the GABA-A receptor; the acetylcholine site at the nicotinic receptor; the substrate site of an enzyme, where the endogenous substrate is the defining ligand.
- Allosteric site BCSO:0534: topographically distinct, defined by changing the behaviour of this site rather than by recognising the native ligand. The pair is complementary and exhaustive for a given native ligand, which is why the two classes must be read together.
- Binding site BCSO:0536: the genus. Every orthosteric site is a binding site; a target may have several binding sites of which only one is orthosteric for a given endogenous agonist.
- Pharmacological target BCSO:0529: the entity that bears the site. A record that names a target without a site cannot say whether two ligands compete, which is the main reason this class exists [S1, high].
- Receptor BCSO:0635: the commonest bearer, but not the only one; enzymes and transporters have orthosteric sites under this definition, with substrate or transported species as the defining ligand.
- Active site, in enzymology: the same idea with a different word. A profile should map the two or it will carry duplicate concepts.
- The site is not the occupancy of the site: Occupancy BCSO:0548 is a time-indexed fraction of a population of such sites, and the two are at different scales (A53).

## 4. Necessary conditions
- A target with a defined endogenous agonist or substrate. Where no endogenous ligand exists, as at an orphan receptor, no site can be called orthosteric and the record must say "site of unknown status".
- Recognition of that ligand at this site, demonstrated by mutation, structure or competition; inference from pharmacology alone is weaker and should be graded as such.
- A declared target, since the same chemical pocket on two targets is two sites.
- A declared scale: the site is a region of one molecule, while the quantities computed from it are properties of populations (A53).

## 5. Required attributes
- `target_ref`, `endogenous_ligand_ref`, `evidence_kind` (structure, mutagenesis, competition), `competing_ligands` list, `K_D` per ligand at this site, `structural_reference` where available, `species` and `subtype`, `system_ref` (A45).

## 6. Connections
- part of (BCSOR:001) BCSO:0635 Receptor: the site is a proper part of the receptor molecule, which is the mereological fact that justifies treating site-level and target-level statements as different claims.
- bound by (BCSOR:120) BCSO:0522 Endogenous ligand: the defining relation of the class; the endogenous agonist is what makes the site orthosteric rather than merely occupied.
- site of action of (BCSOR:122) BCSO:0517 Agonist: an exogenous agonist initiates its effect here, which is why an agonist and the native signal are mutually exclusive at the same instant on the same site.
- coupled to (BCSOR:097) BCSO:0534 Allosteric site: the conformational coupling between the two sites is the mechanism of allosteric modulation, and the coupling's magnitude is the cooperativity that NAM BCSO:0545 and PAM BCSO:0555 records report.
- constrained by (BCSOR:018) BCSO:0537 Competitive antagonism: shared occupancy of this site is what makes competition possible, and therefore what makes a block surmountable; the relation records that this site is where that constraint bites.
- Incoming: Binding site BCSO:0536 is the parent; Antagonist BCSO:0518, Partial agonist BCSO:0528 and Inverse agonist BCSO:0541 all bind here; Negative and Positive allosteric modulators BCSO:0545 and BCSO:0555 are defined by not binding here.

## 7. Domain profile bindings
Not warranted: binding-site regions are represented in structural resources by residue ranges and structure identifiers rather than by clinical terminology codes, and the release's domain profiles cover clinical and measurement vocabularies, not structural ones. [authoring judgment]

## 8. Physiological exemplar
The catecholamine site of the alpha-1 adrenoceptor on vascular smooth muscle. Noradrenaline, whether released from sympathetic terminals during baroreflex compensation or infused for shock, binds in a pocket formed by the transmembrane helices and stabilises the active conformation, and the same site is the one at which an alpha-blocker such as phentolamine competes [S1, high] [S2, high]. Two consequences follow for the shared case. Because the infused drug and the endogenous transmitter are the same molecule at the same site, their occupancies add, so in a patient with high endogenous catecholamine output the infusion is adding to an already occupied site and the incremental effect per microgram is smaller than in a patient with low output [S3, moderate] [S4, high]. And because the beta-1 antagonist a patient may be taking binds the orthosteric site of a different receptor, its block is competitive and in principle surmountable by raising catecholamine concentration, with a dose ratio of 1 + [B]/K_B [S5, high].

## 9. Failure and pathophysiology
The site itself fails in three ways relevant to reasoning. Mutation or variant structure changes recognition, so a ligand's affinity in a patient need not be its affinity in the reference assay; this is routine in oncology target pharmacology and is the structural basis of some acquired resistance [S6, high]. Covalent modification removes the site until the protein is resynthesised, which is why irreversible antagonism's offset follows resynthesis rather than clearance [S1, high]. And the conceptual failure specific to this class is the unnamed site: a record that asserts two agents act at "the receptor" without naming the site cannot predict whether they compete, so it cannot predict surmountability, which is the decision-relevant property [S5, high] [authoring judgment].

## 10. Observables and measurement
Site identity is established structurally, by co-crystal or cryo-electron microscopy structures, or functionally, by site-directed mutagenesis abolishing the native ligand's action, or pharmacologically, by mutually exclusive binding in competition experiments, which is the weakest of the three because a bounded, saturating competition curve indicates allosteric rather than shared-site action [S7, high] [S8, high]. The quantity measured at the site is affinity, reported as K_D in mol/L per ligand, with occupancy derived from it [S8, high]. Limits: competition data alone cannot distinguish a shared site from strong negative cooperativity, which is the practical reason Schild slope and ceiling behaviour are checked [S5, high] [S7, high].

## 11. Temporal behaviour
The site persists as long as the protein does, so its own time scale is that of target turnover, hours to days, while occupancy of it changes on the time scale of binding, milliseconds to minutes [S1, high]. For a short-lived endogenous agonist such as noradrenaline, with a plasma half-life of about 2 to 3 minutes, the site is occupied in bursts rather than continuously, which is why endogenous signalling has a temporal pattern that a steady infusion does not reproduce [S3, moderate].

## 12. Clinical reasoning use
Question: do these two agents compete, and can one be overcome by more of the other? That question is answerable only at site level, and it determines whether escalation is a strategy or a waste. Ignoring the site produces the error of treating all blockade as surmountable, or all as insurmountable, and both lead to the wrong next action [S5, high] [S1, high]. The class also carries the quieter point that an infused agonist shares its site with the patient's own transmitter, so the dose-response relation observed at the bedside is for the sum and not for the drug [S3, moderate] [S4, high].

## 13. Intervention and pharmacological evidence
The practical use of site identity is in predicting surmountability, which Schild analysis operationalises and which decides whether more agonist is a therapeutic option; this is mechanistic pharmacology [Evidence: mechanistic] [S5, high]. Structure-based descriptions of the orthosteric pocket of aminergic G protein-coupled receptors are established from crystallographic work and underpin the design of both competitive and allosteric ligands [Evidence: mechanistic] [S7, high]. Clinically, the fact that infused and endogenous catecholamines share the site is part of the rationale for titrating a pressor to a pressure target rather than to a fixed rate, since the patient's own output is an unmeasured co-occupant [Evidence: guideline] [S4, high].

## 14. Non-biological realization
The primary input channel of a module: the address or slot its native caller uses, as distinct from a configuration side channel. Two inputs that must use the same slot contend, so the stronger or more frequent one wins, while an input on a side channel changes how the slot's contents are handled without competing for it. The engineering distinction carries the same prediction as the pharmacological one, that contention is surmountable and side-channel interference is not. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
The site is the locus at which mass-action binding is written: f_occ = C/(C + K_D) for one ligand, and for n mutually exclusive ligands at the same site f_occ,i = (C_i/K_i)/(1 + sum_j C_j/K_j), whose form is the formal content of "the same site". Two testable consequences distinguish shared-site from allosteric action: the dose ratio DR = 1 + B/K_B grows without bound in the shared-site case, giving a Schild slope of unity; and the sum of all fractional occupancies at the site cannot exceed 1, which is a conservation statement a validator can check and which does not hold across distinct sites [S5, high] [S8, high].

## 16. Parameters and ranges
- equilibrium dissociation constant of a ligand at this site | K_D | per ligand-site pair, in concentration units | mol/L | [S8, high]
- competitor dissociation constant at the same site | K_B | per antagonist-site pair | mol/L | [S5, high]
- occupied fraction of the site population by one ligand | f_occ | 0 to 1, with all ligands at the site summing to at most 1 | dimensionless | [S8, high]
- agonist dose ratio produced by a competitor at this site | DR | 1 + [B]/K_B, unbounded as [B] rises | dimensionless | [S5, high]
- Schild slope expected for two ligands at one site | m_Schild | 1 | dimensionless | [S5, high]
- number of orthosteric sites per receptor molecule for a monomeric aminergic receptor | n_site | 1 | count | [S7, high]
- noradrenaline plasma half-life, setting the burst pattern of native occupancy at this site | t_half_NA | about 2 to 3 | min | [S3, moderate]

## 17. Computational realization
A `BindingSite` record with `kind = orthosteric`, `{target_ref, endogenous_ligand_ref, evidence_kind, structural_reference, species, subtype, ligands[{ligand_ref, K_D, source}]}`, with the site as the key under which competition is computed. RT04 (type and unit checker) enforces that the fractional occupancies recorded against one site sum to at most 1, which is the structural invariant this class contributes; RT05 (semantic validator) refuses a competition claim between two ligands whose site assignments differ or are missing, and refuses to call a site orthosteric when no endogenous ligand is declared; RT07 computes shared-site competition and the unbounded dose ratio only for ligands keyed to the same site, routing distinct-site pairs to the allosteric form instead; RT03 records the evidence kind, since structural, mutational and pharmacological assignments carry different confidence (A13-adjacent). [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. The site is what makes P018 MechanismMatched checkable at the level that matters for action: a rationale that names a target but not a site cannot state whether the agent competes with the endogenous signal, and competition is the property that decides whether escalation can work [S9, high]. Through surmountability it feeds P007 ActionAdmissible, since an escalation plan is admissible only where the block it faces is shared-site.

## 19. Executable check
`site_competition(site_ref, ligands)` returns per-ligand occupancies and the dose ratio for a declared pair. It refuses to compute competition between ligands assigned to different sites; refuses to call a site orthosteric without a declared endogenous ligand, returning "site of unknown status"; refuses occupancies at one site that sum above 1; refuses to infer shared-site action from a competition curve alone when the curve plateaus, which indicates allosteric action; and refuses to transport a K_D measured at a different species or subtype of the site without a declared transport assumption.

## 20. Falsifier
If mutation of the residues claimed to form the site left the endogenous agonist's action intact while mutation elsewhere abolished it, the site assignment is wrong. If a ligand said to share the site produced a saturating, bounded shift of the endogenous agonist's curve rather than an unbounded parallel one, it is acting at a distinct site. At class level: if an agent could occupy the orthosteric site fully while the endogenous agonist retained its full effect, the mutual-exclusivity premise that gives the class its predictive power would be false.

## 21. Competency questions
- Do these two ligands occupy the same site, and therefore can one be overcome by more of the other?
- Which ligand defines this site as orthosteric, and is that the signal the patient actually has?
- Is the affinity recorded for this site from the same species and subtype as the patient's target?

## 22. Axiom bindings
- A01 Contextualized identity: a site is identified relative to a named target, species and subtype.
- A34 Semantic determinacy: site assignment has declared evidence kinds, and the occupancy sum at a site has a declared bound.
- A45 Reference contextuality: dissociation constants at the site are reported with the preparation and conditions in which they were measured.
- A53 Scale binding: the site is a region of one molecule while occupancy is a property of a population of such molecules, and the two must not be stated at one scale.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, receptor structure and adrenergic transmission (chapter and page to confirm).
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and adrenergic agonists and antagonists chapters (edition and page to confirm).
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S6: Lynch TJ et al., 2004, Activating mutations in the epidermal growth factor receptor underlying responsiveness of non-small-cell lung cancer to gefitinib, New England Journal of Medicine 350(21):2129 to 2139; cited here only for the general point that site-level structural variation changes ligand responsiveness, details not re-extracted.
- S7: Rasmussen SGF et al., 2011, Crystal structure of the beta2 adrenergic receptor-Gs protein complex, Nature 477(7366):549 to 555; structural description of the aminergic orthosteric pocket, details not re-extracted for this record.
- S8: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S9: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P007 and P018.

## 24. Known gaps and limitations
Release finding: the definition presupposes an endogenous agonist, so it does not cover the orthosteric site of an enzyme or transporter, where the defining ligand is a substrate rather than an agonist, nor orphan receptors, where no endogenous ligand is known. The module's Pharmacological target BCSO:0529 explicitly includes enzymes, channels and transporters, so the two definitions do not line up and this record reads "endogenous agonist" as "endogenous ligand that the site is specialised for", with substrate as the enzymatic case. Second finding: the parent Binding site BCSO:0536 has the upper-level parent Entity rather than a BCSO class, so nothing in the ontology states that a binding site is part of a target; the BCSOR:001 part of link to Receptor BCSO:0635 does that for the receptor case only, and an enzyme instance would need its own link. Third: the class has no way to express that two sites on one target are conformationally coupled with a magnitude; BCSOR:097 coupled to carries the fact, and the magnitude, allosteric cooperativity BCSO:0558, is Tier 3. Fourth: "orthosteric" and "active site" are the same concept in two vocabularies, and the release carries only one, so enzyme profiles will need a synonym declaration. Wanted links: BCSOR:077 BCSO:0558 Allosteric cooperativity, Tier 3; BCSOR:001 BCSO:0529 Pharmacological target as a generic bearer, which would duplicate the receptor link and so was not asserted.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
