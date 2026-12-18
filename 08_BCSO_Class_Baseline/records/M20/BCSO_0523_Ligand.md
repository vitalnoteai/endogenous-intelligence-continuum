---
id: BCSO:0523
label: Ligand
module: M20
parent: Role
constraints: A01, A03, A34
predicates: none
links:
  - BCSOR:120 BCSO:0635 | binds: a ligand associates with a receptor at a defined site
  - BCSOR:120 BCSO:0529 | binds: a ligand associates with a pharmacological target, which need not be a receptor
  - BCSOR:110 BCSO:0574 | role of: an administered agent bears the ligand role once it reaches a site it binds
  - BCSOR:003 BCSO:0519 | a ligand participates in the binding process as one of its two partners
  - BCSOR:117 BCSO:0516 | has quality: each ligand-target pair carries an affinity
---
# BCSO:0523 Ligand

## 1. Identity
ID BCSO:0523, label Ligand, module M20 Pharmacodynamics & Modulation, frozen parent Role.
Frozen definition: "An entity that binds to a defined site on a target to form a complex; binding alone implies no functional consequence (IUPHAR)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A role, borne by a material entity (a small molecule, peptide, ion, protein or antibody) in relation to a named site. The same molecule is a ligand at one target and not at another, so the role is contextual. Parent Role fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one entity bearing the binding role at one named site: noradrenaline at alpha-1 adrenoceptors, metoprolol at beta-1 adrenoceptors, citrate at ionized calcium during massive transfusion.
- Agonist BCSO:0517, Antagonist BCSO:0518, Partial agonist BCSO:0528, Endogenous ligand BCSO:0522: subroles distinguished by what, if anything, binding produces and where the ligand comes from. Ligand itself asserts nothing about consequence, which is the point of the class [S1, high].
- Modulator BCSO:0526: defined by effect on a function, not by binding; a modulator need not bind the function it modulates, and a ligand need not modulate anything.
- Signalling messenger BCSO:0637: defined by carrying information from an emitter; a messenger is a ligand when it binds a receptor, and the two roles come apart for messengers that act physically (temperature, stretch).
- Administered agent BCSO:0574: a role about origin and disposition, not about binding.
- Substrate (not a BCSO class in this release): binds an enzyme and is chemically transformed; a ligand is not required to be transformed.

## 4. Necessary conditions
- A defined site on a named target. Without a site, "binds" has no referent.
- Specific, saturable association, so that binding can be displaced or saturated. Non-specific partition into membranes is not a ligand relation.
- No requirement of functional consequence. Adding one would collapse the class into Agonist.

## 5. Required attributes
- `entity_ref`, `target_ref`, `site_ref`, `affinity_ref` (BCSO:0516), `origin` (endogenous or exogenous), `reversibility`, `declared_context` naming the system and preparation (A01), `time` where the role assertion is time dependent (A02).

## 6. Connections
- is_a Role (upper level, not one of the 300).
- binds (BCSOR:120) BCSO:0635 Receptor: the canonical case, a ligand at a recognition site of a sensor.
- binds (BCSOR:120) BCSO:0529 Pharmacological target: the general case, covering enzymes, channels, transporters and structural proteins.
- role of (BCSOR:110) BCSO:0574 Administered agent: an infused drug bears the ligand role at the targets it reaches.
- participates in (BCSOR:003) BCSO:0519 Binding: the ligand is one partner of the association.
- has quality (BCSOR:117) BCSO:0516 Affinity: the pair-level disposition that sets how much binds at a given concentration.
- Incoming: Agonist BCSO:0517, Antagonist BCSO:0518 and Endogenous ligand BCSO:0522 are subclasses; Mechanism of action BCSO:0524 names the ligand and its site.

## 7. Domain profile bindings
Not warranted: external terminologies code substances and products, not the relational binding role, so a code would silently assert the molecule rather than its role at a site. [authoring judgment]

## 8. Physiological exemplar
In septic shock treated to a mean arterial pressure target of 65 mmHg [S2, high], three ligands are in play at once at adrenoceptors: endogenous noradrenaline released from sympathetic terminals, infused noradrenaline, and, in a patient on chronic metoprolol, the beta-blocker occupying beta-1 sites. All three bear the ligand role; they differ in origin and in what their binding produces [S1, high] [S3, moderate].

## 9. Failure and pathophysiology
The role fails to apply when the molecule never reaches the site: an agent with the right affinity and no access (not absorbed, not distributed to the compartment, bound to plasma protein) is a ligand in vitro and nothing in vivo. The reasoning failure is to treat a binding table as a prediction of effect, skipping both exposure and efficacy [S1, high] [S4, high].

## 10. Observables and measurement
Binding of a ligand is observed indirectly: displacement of a labelled ligand, saturation binding, receptor occupancy imaging (for example PET occupancy studies in brain targets), or thermal and biophysical shift assays. Unit: fraction occupied (dimensionless, 0 to 1) or bound concentration (mol/L). Limits: occupancy measurement in peripheral tissue at the bedside is usually impossible, so clinical practice substitutes exposure plus known affinity [S4, high] [authoring judgment].

## 11. Temporal behaviour
The role persists only while the entity is present at the site. Residence time ranges from milliseconds (ions at channel sites) to effectively permanent (covalent ligands). For infused noradrenaline the role turns over within minutes of stopping the infusion, tracking its plasma half-life of about 2 to 3 minutes [S3, moderate].

## 12. Clinical reasoning use
Question: what is actually sitting on this target right now, from all sources at once? The error from ignoring the class is to reason about a drug and forget the endogenous ligand it competes with: in shock, endogenous catecholamine concentrations are high, so a given dose of an exogenous agonist or antagonist does not behave as it would in a resting patient [S1, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
The separation of binding from effect is the basis for using a labelled or unlabelled competitor to characterise a receptor independently of response, and for antidotes that act by occupying a site without activating it [Evidence: mechanistic] [S1, high]. Clinically, target engagement evidence is treated as distinct from outcome evidence: engagement without response reopens the mechanism question rather than prompting a dose increase alone [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
A query vector that matches a key in an attention layer, or a message whose signature matches a handler's interface: matching selects the slot, while whether anything happens is decided by the handler. Mapping kind: heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
The role is the predicate Binds(e, s) holding for entity e and site s, with a quantitative witness KD. Under mass action at equilibrium, bound ligand [LR] = Bmax[L]/([L] + KD) and the occupied fraction f_occ = [L]/([L] + KD). With two ligands competing for one site, f_occ,A = [A]/KA / (1 + [A]/KA + [B]/KB), which is the formal statement that endogenous and administered ligands share the target [S5, high].

## 16. Parameters and ranges
- occupied fraction | f_occ | 0 to 1 | dimensionless | [S5, high]
- maximum binding capacity of the site population | B_max | preparation-specific | mol per mg protein or sites per cell | [S5, high]
- ligand concentration at the site | C | assay or model dependent; clinical estimates come from exposure models | mol/L | [S5, high]
- noradrenaline infusion rate range in shock (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | D_NA | 0.01 to 1 | microgram/kg/min | [authoring judgment]
- mean arterial pressure target used to titrate it | MAP_target | 65 | mmHg | [S2, high]

## 17. Computational realization
A `LigandRole` edge `{entity_ref, target_ref, site_ref, origin, affinity_ref, reversible, evidence_ref}` rather than a property of the molecule record, so the same substance can bear the role at several targets with different affinities. RT03 (ontology and profile resolver) resolves substance and target identifiers; RT05 (semantic validator) refuses a ligand role asserted with no site and refuses to infer any effect from a ligand edge alone, which is the computational form of the definition's last clause; RT07 combines ligand edges with exposure to compute competitive occupancy across all ligands present. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. Ligand edges are inputs to P018 MechanismMatched, which requires an intervention's target and rationale to link to a maintained mechanism: the ligand edge is the first half of that link, and P018 is not satisfied by a ligand edge alone [S6, high].

## 19. Executable check
`ligand_role_valid(edge)` requires entity, target, site, origin and an affinity reference or an explicit "affinity unknown" flag. It refuses an edge with no site, refuses to upgrade a ligand edge to an agonist or antagonist edge without an efficacy value, and refuses to compute occupancy from concentration alone when KD is absent, returning UNKNOWN rather than zero (A12-style discipline is inherited from the validator).

## 20. Falsifier
If a labelled version of the entity showed no saturable, displaceable binding at the named site in the declared preparation, the role assertion is wrong. Conversely, if the effect attributed to the entity persisted undiminished when the named site was removed (knockout, irreversible blockade), the site is not where its action begins, whatever the binding table says.

## 21. Competency questions
- Which entities, endogenous and administered, are bound at this target in this patient now?
- Does this agent bind the target it is said to act on, at a concentration this patient can reach?
- Is an observed effect attributable to this ligand's binding, or to another ligand at the same site?

## 22. Axiom bindings
- A01 Contextualized identity: the ligand role is asserted relative to a declared target, site and preparation.
- A03 Observation-state separation: a binding assay result is not identical to occupancy in the patient.
- A34 Semantic determinacy: the role needs declared cardinality (one entity, one site) and value domains for validation.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act and on adrenergic transmission (chapter and page to confirm); not verified online in this pass.
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; dosage and administration and clinical pharmacology sections (label version and revision date to confirm); not verified online in this pass.
- S4: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter (edition and page to confirm); not verified online in this pass.
- S5: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S6: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P018.

## 24. Known gaps and limitations
Release finding: Ligand is parented to Role while its own subclasses Agonist, Antagonist and Partial agonist are defined by efficacy, which is a disposition of the pair rather than a role of the entity; the hierarchy therefore mixes role and disposition criteria. It is workable but a later release should say explicitly that the subroles are role-plus-efficacy conjunctions. The definition says "an entity", which leaves open whether a physical stimulus (stretch, voltage, light) that activates a sensor is a ligand; this record says no and treats those under Signalling messenger BCSO:0637. Wanted link: BCSOR:120 BCSO:0536 Binding site, Tier 2, which is the proper target of the binds relation rather than the whole target.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
