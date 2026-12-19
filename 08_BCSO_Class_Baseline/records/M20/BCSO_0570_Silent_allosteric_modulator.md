---
id: BCSO:0570
label: Silent allosteric modulator
module: M20
parent: BCSO:0533
constraints: A01, A34, A45, A53
predicates: none
links:
  - BCSOR:120 BCSO:0534 | binds: the allosteric site, which it occupies without changing orthosteric function
  - BCSOR:122 BCSO:0529 | acts at: the pharmacological target, although its only functional consequence is on other modulators
  - BCSOR:018 BCSO:0558 | constrained by: silence is the condition that the cooperativity factors are both approximately 1
  - BCSOR:043 BCSO:0555 | interacts with: it blocks a positive allosteric modulator by denying it the site
  - BCSOR:043 BCSO:0545 | interacts with: it blocks a negative allosteric modulator in the same way
---
# BCSO:0570 Silent allosteric modulator

## 1. Identity
ID BCSO:0570, label Silent allosteric modulator, module M20 Pharmacodynamics & Modulation, release parent BCSO:0533 Allosteric modulator.
Release definition (RC-3.0 draft, Tier 3): "A ligand that binds an allosteric site without changing orthosteric function but blocks other allosteric modulators (neutral allosteric ligand)."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A role borne by a ligand at an allosteric site, defined by a pair of null values (alpha and beta both approximately 1) together with a positive property, occupancy that excludes other modulators. The parent Allosteric modulator BCSO:0533 fits only in the sense of "ligand at an allosteric site", since the agent modulates nothing orthosteric; the tension is recorded in field 24. [authoring judgment]

## 3. Scope and distinctions
An instance is one ligand at one allosteric site on one target, with cooperativity near unity against the probes tested and demonstrated competition with a known modulator at that site [S1, high].
- Positive allosteric modulator BCSO:0555 and Negative allosteric modulator BCSO:0545: signed cooperativity. This class is the unsigned case, and the three together exhaust the sign of the cooperativity factors at a site.
- Neutral antagonist BCSO:0568: the orthosteric counterpart, zero efficacy at the orthosteric site. The two are structurally parallel and differ in site; a profile that calls both "neutral" without recording the site will conflate them.
- Allosteric cooperativity BCSO:0558: the quantity whose unit value constitutes silence, which is why the class cannot be asserted without cooperativity data.
- Probe dependence BCSO:0569: silence is itself probe-dependent, so an agent silent against one orthosteric ligand may modulate another; this is the single most important qualification on the class and the reason the required attributes list probes.
- Orthosteric site BCSO:0550 and Competitive antagonism BCSO:0537: a silent allosteric modulator competes at the allosteric site and not the orthosteric one, so its interaction with another modulator is competitive while its relation to the agonist is not.
- The separating test: the agent shifts no orthosteric curve by itself, and abolishes another modulator's shift in a concentration-dependent, surmountable way.

## 4. Necessary conditions
- Occupancy of an allosteric site, demonstrated rather than inferred from the absence of orthosteric competition.
- Cooperativity factors not distinguishable from 1 against the probes tested, reported with the detectable effect size (A34).
- Demonstrated interference with at least one known modulator at that site, since without it the agent is merely a binder of unknown consequence.
- Declared probes and pathway, because silence against one probe or on one pathway does not entail silence generally (A45, A53).

## 5. Required attributes
- `ligand_ref`, `target_ref`, `site_ref`, `probes_tested` with `alpha` and `beta` per probe, `detectable_effect_size`, `blocked_modulator_refs` with the concentration dependence of the block, `pathway`, `system_ref`, `response_measure`, `method`, `source_ref`.

## 6. Connections
- is_a BCSO:0533 Allosteric modulator (release parent).
- binds (BCSOR:120) BCSO:0534 Allosteric site: occupancy of that site, with no orthosteric consequence, is the whole of the agent's primary action.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the target is where the agent acts, even though its only functional consequence is on other ligands at the same site.
- constrained by (BCSOR:018) BCSO:0558 Allosteric cooperativity: silence is a condition on the values of that quality, so membership cannot be asserted without it.
- interacts with (BCSOR:043) BCSO:0555 Positive allosteric modulator: the agent blocks potentiation by denying the site, which is the clearest demonstration of its own occupancy.
- interacts with (BCSOR:043) BCSO:0545 Negative allosteric modulator: the same block applies to a negative modulator, so the agent can restore an unmodulated response in either direction.
- Incoming: Positive allosteric modulator BCSO:0555 and Negative allosteric modulator BCSO:0545 name this class as a wanted link in their field 24.

## 7. Domain profile bindings
Not warranted: no clinical or standards terminology distinguishes ligands by the sign of their allosteric cooperativity or by competition at an allosteric site. [authoring judgment]

## 8. Physiological exemplar
Allosteric sites on G-protein-coupled receptors provide the standing example: a ligand occupying the site of a known positive modulator, with no effect of its own on the agonist's concentration-response relationship, abolishes that modulator's potentiation in a concentration-dependent manner; the pattern is reported for modulator sites at several receptor families and is the experimental basis for recognising the class [S1, high] [S2, moderate]. The practical use is as a tool rather than as a therapy: a silent ligand is how an allosteric site is demonstrated to exist and how a modulator's action is assigned to it, which is why the class matters to the evidence behind other modulator claims even where no agent of this kind is given to a patient [S1, high]. In the haemorrhage and shock exemplar there is no instance; the honest statement is that the class belongs to the evidence layer of this module rather than to the bedside case [authoring judgment].

## 9. Failure and pathophysiology
Probe-conditional silence: an agent silent against the probe tested may potentiate or depress another, so the role is assigned against a probe set and not absolutely [S1, high]. Resolution failure: silence is a null, and a system with low amplification or a weakly coupled response can hide a real beta, so the claim must be reported with the detectable effect size rather than as "no effect" [S3, high]. Site misassignment: absence of orthosteric competition does not establish allosteric binding, and an agent that binds nothing at all would satisfy a careless reading of the definition; the required demonstration of interference with a known modulator is what excludes it. Pathway failure: silence on one pathway with modulation on another is possible at a target that signals through more than one [S4, moderate].

## 10. Observables and measurement
Observables: the absence of any shift in the orthosteric concentration-response relationship produced by the agent alone, across the probes tested; and the concentration-dependent abolition of a known modulator's shift. Procedure: orthosteric curves with and without the agent, then a modulator titration in its presence, with the modulator's apparent affinity shifted as the signature of competition at the site [S1, high] [S5, high]. Units: cooperativity factors dimensionless, concentrations in mol/L. Limits: a null result is bounded by the assay's resolution and by the system's amplification, and the number of probes tested bounds the generality of the claim [S1, high] [S3, high].

## 11. Temporal behaviour
Binding and block follow the agent's own association and dissociation kinetics, seconds to minutes for a small molecule; the agent has no effect of its own to have a time course. Where it is used to block a modulator, the relevant dynamic is the competition between the two at the site, which adjusts as either concentration changes in the manner of any reversible competition [S5, high].

## 12. Clinical reasoning use
Question: is an observed potentiation or depression attributable to the allosteric site in question? A silent ligand answers it, by removing the effect without introducing one. In reasoning about a patient the class rarely appears directly; what it contributes is the warrant for the mechanistic claims other modulator records rely on, so ignoring it means accepting those claims with weaker evidence [S1, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
The use of a neutral allosteric ligand to establish that a modulator acts at a given site, and to abolish its effect without perturbing the orthosteric response, is a mechanistic method recommended in the nomenclature literature [Evidence: mechanistic] [S1, high]. No therapeutic use of the class is claimed here; where such agents have been proposed as antidotes to modulator overdose or as site-blocking tools, the proposal rests on the same mechanistic argument and not on outcome evidence [Evidence: mechanistic] [S2, moderate].

## 14. Non-biological realization
A placeholder occupying a side channel so other modifiers cannot use it: a null adapter or a no-op hook registered at an extension point, which changes nothing about the system's behaviour by itself and prevents another extension from attaching. The transferable properties are the pair of nulls plus the positive exclusion, and the same caveat applies, that "changes nothing" is relative to the behaviours measured. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
In the allosteric ternary complex model with orthosteric ligand A, modulators B and C at one allosteric site, silence of C is alpha_C = beta_C = 1 within the detectable effect size for every probe A tested, so A's occupancy and response are unchanged by C alone. Its action appears only in the competition term between B and C at the site: with both present, the fraction of targets carrying B is ([B]/K_B)/(1 + [B]/K_B + [C]/K_C), so B's limiting shift falls by that factor and B's apparent potency is shifted rightward by 1 + [C]/K_C, which is the ordinary competitive form applied at the allosteric site rather than the orthosteric one. The signature is therefore a Schild-like analysis of the modulator by the silent ligand, with unit slope expected, inside an otherwise unchanged orthosteric curve [S1, high] [S5, high] [S6, high].

## 16. Parameters and ranges
- affinity cooperativity factor of the silent ligand with the probes tested | alpha | not distinguishable from 1 within the detectable effect size | dimensionless | [S1, high]
- efficacy cooperativity factor of the silent ligand with the probes tested | beta | not distinguishable from 1 within the detectable effect size | dimensionless | [S1, high]
- dissociation constant of the silent ligand at the allosteric site | K_B | per ligand-target pair, in concentration units; estimated from its block of another modulator | mol/L | [S5, high]
- rightward shift it produces in a modulator's apparent potency | DR | 1 + [C]/K_B for the silent ligand at concentration [C], with unit Schild slope expected | dimensionless | [S5, high]
- orthosteric ligand dissociation constant, which this class leaves unchanged | K_D | per ligand-target pair, in concentration units | mol/L | [S6, high]
- maximal effect of the orthosteric agonist, also unchanged by a silent modulator | E_max | unchanged; a change falsifies the classification for that probe | response units of the declared measure | [S6, high]

## 17. Computational realization
A `SilentAllostericModulator` record `{ligand_ref, target_ref, site_ref, probes_tested with factors, detectable_effect_size, blocked_modulators, pathway, system_ref}` whose classification is derived from the cooperativity records rather than stored as a drug property. RT04 (type and unit checker) requires the detectable effect size with every null factor (A34); RT05 (semantic validator) refuses a silence claim with no demonstrated interference with a known modulator, refuses one tested against a single probe (A45), and refuses to transport silence across pathways (A53); RT07 (plan composer) uses the agent only to block modulation, never to produce an effect; RT11 (monitor) reclassifies the agent if any orthosteric shift appears against a new probe. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class serves P006 EvidenceSufficient, because the mechanistic claims of other modulator records are better evidenced when a silent ligand has localised the action to a site, and P018 MechanismMatched, where an agent whose only mechanism is exclusion of another modulator needs a match expressed against that modulator rather than against a physiological function [S7, high].

## 19. Executable check
`silent_allosteric_modulator_valid(record)` requires the ligand, target, site, at least two probes with cooperativity factors and the detectable effect size, a demonstrated block of at least one known modulator with its concentration dependence, and the pathway and system. It refuses a claim of silence resting on a single probe; refuses a bare null with no detectable effect size; refuses a record with no demonstrated interference, which would be indistinguishable from an inactive compound; and refuses to carry silence to another pathway without a declared transport assumption.

## 20. Falsifier
If an agent classified silent were shown to shift an orthosteric concentration-response curve, in either direction, against any adequately tested probe under the declared pathway, the classification would be wrong for that probe. At class level: if no ligand were ever found to occupy an allosteric site while leaving orthosteric function unchanged, the class would have no instances, and the demonstrations that assign modulator action to particular sites would lose their main tool.

## 21. Competency questions
- Does this agent change the response to the agonist by itself, or only the action of another modulator?
- Is the observed modulation attributable to this allosteric site?
- Against which probes has silence been demonstrated, and what effect size could the assay have detected?

## 22. Axiom bindings
- A01 Contextualized identity: the classification inherits the probes, pathway and system it was established in.
- A34 Semantic determinacy: a null cooperativity needs a declared detectable effect size and value domain to be checkable.
- A45 Reference contextuality: silence is defined against a named probe set, and the set is part of the claim.
- A53 Scale binding: silence on one pathway or in one preparation does not project to another.

## 23. Source register
- S1: Christopoulos A, Changeux JP, Catterall WA, Fabbro D, Burris TP, Cidlowski JA, Olsen RW, Peters JA, Neubig RR, Pin JP, Sexton PM, Kenakin TP, Ehlert FJ, Spedding M and Langmead CJ, 2014, International Union of Basic and Clinical Pharmacology. XC. Multisite pharmacology: recommendations for the nomenclature of receptor allosterism and allosteric ligands, Pharmacological Reviews 66(4):918 to 947; cited for neutral allosteric ligands, probe dependence and the reporting of nulls; not opened in this session.
- S2: Christopoulos A and Kenakin T, 2002, G protein-coupled receptor allosterism and complexing, Pharmacological Reviews 54(2):323 to 374; cited for reported site-blocking ligands; not opened in this session, graded moderate.
- S3: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606; cited for the reporting of null efficacy with a detectable effect size.
- S4: Kenakin T, 2011, Functional selectivity and biased receptor signaling, Journal of Pharmacology and Experimental Therapeutics 336(2):296 to 302; cited for pathway-dependent classification; pages not independently verified.
- S5: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58; cited for the competitive analysis applied here at the allosteric site.
- S6: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S7: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006 and P018.

## 24. Known gaps and limitations
Release finding: the parent Allosteric modulator BCSO:0533 is strained, because this agent modulates no orthosteric function; it is a ligand at an allosteric site whose only functional consequence is on other ligands. "Allosteric site ligand" would be a better parent, and the release has no such class. Second finding: the definition's "without changing orthosteric function" is a null with no required resolution, so it is satisfiable by a poorly powered assay; A34 and the required detectable effect size carry that here. Third: the definition does not mention probe dependence, although silence against one probe does not entail silence against another, and Probe dependence BCSO:0569 in the same module says exactly that; the record requires at least two probes, which is stricter than the definition. Fourth: no relation in this release expresses "competes for the same site as", which is the whole mechanism of this class; the two BCSOR:043 interacts with links to BCSO:0555 and BCSO:0545 are the nearest available and lose the site information, which has to be recovered from field 6 and the attributes.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
