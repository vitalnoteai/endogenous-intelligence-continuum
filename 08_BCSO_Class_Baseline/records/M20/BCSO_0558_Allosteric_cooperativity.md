---
id: BCSO:0558
label: Allosteric cooperativity
module: M20
parent: Quality
constraints: A01, A34, A45, A53
predicates: none
links:
  - BCSOR:117 BCSO:0533 | quality of: cooperativity is the quality borne by an allosteric modulator together with the orthosteric ligand it is measured against
  - BCSOR:117 BCSO:0555 | quality of: a positive allosteric modulator is the case in which alpha, beta or both exceed 1
  - BCSOR:117 BCSO:0545 | quality of: a negative allosteric modulator is the case in which alpha, beta or both fall below 1
  - BCSOR:026 BCSO:0519 | mediated by: reciprocal conformational coupling between two occupied sites is what carries the influence
  - BCSOR:025 BCSO:0516 | contributes to: alpha multiplies the orthosteric ligand's affinity at the modulated target
  - BCSOR:025 BCSO:0521 | contributes to: beta scales the efficacy of the orthosteric ligand once bound
  - BCSOR:097 BCSO:0569 | coupled to: alpha and beta are specific to the orthosteric probe, so cooperativity and probe dependence are read together
  - BCSOR:018 BCSO:0534 | constrained by: the coupling exists only where a topographically distinct site is available to be occupied
---
# BCSO:0558 Allosteric cooperativity

## 1. Identity
ID BCSO:0558, label Allosteric cooperativity, module M20 Pharmacodynamics & Modulation, release parent Quality.
Release definition (RC-3.0 draft, Tier 3): "The magnitude and direction of reciprocal influence between allosteric and orthosteric ligands on affinity (alpha) and efficacy (beta)."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A quality of a ternary arrangement, not of a molecule: it inheres jointly in a modulator, an orthosteric ligand and a target, and is expressed as two dimensionless factors. The release parent Quality fits, provided the bearer is read as the pair-at-a-target rather than the modulator alone. [authoring judgment]

## 3. Scope and distinctions
An instance is one modulator, one orthosteric ligand, one target and one response, with alpha and beta stated: for example a benzodiazepine's positive cooperativity with GABA at GABA-A receptors, or cinacalcet's with extracellular calcium at the calcium-sensing receptor [S1, high] [S2, moderate].
- Allosteric modulator BCSO:0533 and its signed subclasses BCSO:0555 and BCSO:0545: the entity roles. This class is the quantity that decides which role an agent holds for a given probe, so the role is derived from the cooperativity and not the other way round.
- Probe dependence BCSO:0569: the observation that alpha and beta change with the orthosteric ligand. Cooperativity is the measured coupling; probe dependence is its variability across probes.
- Competitive antagonism BCSO:0537: mutually exclusive occupancy of one site, which is the limiting case alpha = 0 in the binding term rather than a finite coupling factor.
- Hill coefficient BCSO:0563: steepness of one curve, often called "cooperativity" in biochemistry. The two senses are distinct: a homotropic Hill coefficient above 1 can arise without any allosteric ligand, and alpha above 1 need not steepen a curve.
- Silent allosteric modulator BCSO:0570: alpha and beta both approximately 1 with the site still occupied, which is why the class must admit the neutral value as well as the signed ones.
- Stimulus-response coupling efficiency BCSO:0571: system amplification, which converts a given beta into a visible response change and so decides whether cooperativity is observable at all.

## 4. Necessary conditions
- Two topographically distinct sites on one target, both occupiable at once. Remove this and the interaction is orthosteric competition.
- Reciprocity: the influence runs both ways by thermodynamic necessity in the binding term, so an alpha asserted in one direction only is incomplete [S3, high].
- A named orthosteric probe, since alpha and beta have no value without one (A45).
- A declared response measure and system for beta, which is efficacy-side and therefore system-filtered (A53).

## 5. Required attributes
- `modulator_ref`, `orthosteric_ligand_ref`, `target_ref`, `alpha` (affinity cooperativity), `beta` (efficacy cooperativity), `alpha_beta_product` where only the composite is identifiable, `system_ref`, `response_measure`, `model` (allosteric ternary complex model or operational allosteric model), `method`, `source_ref`.

## 6. Connections
- is_a Quality (upper level, not one of the 300).
- quality of (BCSOR:117) BCSO:0533 Allosteric modulator: the modulator is the bearer, jointly with the probe it is measured against.
- quality of (BCSOR:117) BCSO:0555 Positive allosteric modulator: positive cooperativity is what makes an agent a PAM for that probe.
- quality of (BCSOR:117) BCSO:0545 Negative allosteric modulator: negative cooperativity is what makes an agent a NAM for that probe.
- mediated by (BCSOR:026) BCSO:0519 Binding: the coupling is realised through the conformational consequences of two simultaneous binding events.
- contributes to (BCSOR:025) BCSO:0516 Affinity: the observed orthosteric dissociation constant becomes K_D/alpha in the presence of a saturating modulator.
- contributes to (BCSOR:025) BCSO:0521 Efficacy: beta multiplies the stimulus generated per occupied orthosteric site.
- coupled to (BCSOR:097) BCSO:0569 Probe dependence: the same modulator can carry alpha above 1 with one agonist and below 1 with another, so the two classes are recorded as a pair.
- constrained by (BCSOR:018) BCSO:0534 Allosteric site: no distinct site, no cooperativity.
- Incoming: Allosteric site BCSO:0534, Orthosteric site BCSO:0550, Allosteric modulator BCSO:0533, Positive allosteric modulator BCSO:0555 and Negative allosteric modulator BCSO:0545 all name this class as a wanted link in their field 24.

## 7. Domain profile bindings
Not warranted: no clinical or standards terminology in the named domain profiles carries a code for a cooperativity factor between two ligands at one target. [authoring judgment]

## 8. Physiological exemplar
GABA-A receptors in the central nervous system: a benzodiazepine occupies a site at the alpha-gamma subunit interface, distinct from the GABA site, and increases the receptor's apparent affinity for GABA, so the same synaptic GABA concentration produces more chloride conductance, while the agent alone opens no channels [S1, high]. The ceiling is the clinically important feature, since the effect cannot exceed what full GABA occupancy would give, which is the standard mechanistic account of the comparatively flat high-dose behaviour of benzodiazepines relative to agents acting at the orthosteric site [S1, high] [S4, moderate]. In the shock exemplar the class has only an indirect part: catecholamine action at adrenoceptors is orthosteric, and no allosteric modulator is in routine vasopressor use, so cooperativity enters only when a sedative acting this way is co-administered [authoring judgment].

## 9. Failure and pathophysiology
Three characteristic failures. Composite identifiability: in many fitted datasets only the product alpha·beta is identifiable, so a record stating alpha alone is reporting a model artefact [S3, high]. Probe substitution: a cooperativity measured against a synthetic agonist can reverse sign against the endogenous one, which is the central hazard of transporting modulator data into physiology [S5, high]. Saturability misreading: because the effect plateaus once the allosteric site is saturated, escalating a modulator beyond that point adds off-target exposure without adding effect, and a plateau here is the expected behaviour of the class, not a treatment failure [S1, high] [S3, high].

## 10. Observables and measurement
Observables: the limiting shift in the orthosteric concentration-response curve at saturating modulator (which converges to alpha·beta rather than growing without bound), and the curvature of a Schild-style plot that plateaus instead of rising with unit slope [S3, high] [S6, high]. Procedure: orthosteric curves across several modulator concentrations, fitted with the allosteric ternary complex model or its operational extension; alpha and beta are dimensionless, with 1 meaning no coupling. Limits: separating alpha from beta requires an independent binding measurement or a system in which the two have distinguishable signatures, and in a high-amplification system a large beta is invisible because the response is already at ceiling [S3, high] [S7, high].

## 11. Temporal behaviour
The coupling itself is a property of the bound complex and is established on the time scale of modulator association, typically sub-second to seconds for a small molecule at an accessible site; the observable consequence follows the orthosteric ligand's own signalling kinetics [S1, high]. It does not drift with time of its own accord, but the apparent value changes when receptor composition changes, for instance with subunit expression shifts over days [S1, high].

## 12. Clinical reasoning use
Question: will adding this modulator raise the response to the ligand already present, and by how much at most? The answer is bounded by alpha·beta in a way that an orthosteric agonist's answer is not, so the class separates "add a modulator" from "add more agonist" as distinct plans with different ceilings. The error from ignoring it is to treat a modulator as a weak agonist, and so to escalate it when the plateau is reached, or to assume that a modulator potentiating one agonist will potentiate the endogenous one [S1, high] [S5, high].

## 13. Intervention and pharmacological evidence
The use of positive allosteric modulation to raise a response only where the endogenous ligand is already acting, preserving the spatial and temporal pattern of physiological signalling, is the standing mechanistic rationale for modulator development, and the nomenclature and parameters used to state it are IUPHAR recommendations [Evidence: mechanistic] [S3, high]. The saturable ceiling is the mechanistic basis for the expectation of a self-limiting overdose profile relative to orthosteric agonists at the same target; this is a mechanism-level claim and not an outcome claim [Evidence: mechanistic] [S1, high] [S4, moderate].

## 14. Non-biological realization
An interaction coefficient between a modifier input and the primary input: an adapter or a scaling parameter that multiplies the effect of a prompt already present but produces nothing when the prompt is absent, with a ceiling set by the primary input's own maximum. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Allosteric ternary complex model with orthosteric ligand A, modulator B and target R: occupancy of A is f_A = ([A]/K_D)(1 + alpha[B]/K_B) / (1 + [A]/K_D + [B]/K_B + alpha[A][B]/(K_D·K_B)), so a saturating concentration of B multiplies A's apparent affinity by alpha. Response adds the efficacy term: in the operational allosteric model the stimulus becomes proportional to beta·tau·f_A, so the attainable fold-shift in the curve converges to alpha·beta as [B] grows, instead of increasing linearly as DR = 1 + [B]/K_B does for competitive antagonism. alpha = beta = 1 is no cooperativity, alpha·beta > 1 positive, alpha·beta < 1 negative, and alpha = 0 recovers mutually exclusive binding [S3, high] [S6, high] [S7, high].

## 16. Parameters and ranges
- affinity cooperativity factor between modulator and orthosteric probe | alpha | 1 means no coupling; above 1 positive, below 1 negative, 0 mutually exclusive | dimensionless | [S3, high]
- efficacy cooperativity factor applied to the orthosteric ligand's stimulus | beta | 1 means no coupling; above 1 potentiates, below 1 depresses | dimensionless | [S3, high]
- limiting fold-shift of the orthosteric curve at saturating modulator | DR | converges to alpha·beta, in contrast with 1 + [B]/K_B for competition | dimensionless | [S6, high]
- orthosteric ligand dissociation constant modified by the coupling | K_D | per ligand-target pair, in concentration units | mol/L | [S3, high]
- modulator dissociation constant at the allosteric site | K_B | per modulator-target pair, in concentration units | mol/L | [S3, high]
- transducer ratio through which beta becomes a visible response change | tau | system-specific; high values hide a positive beta at the ceiling | dimensionless | [S7, high]

## 17. Computational realization
A `Cooperativity` record `{modulator_ref, probe_ref, target_ref, alpha, beta, identifiable_separately, system_ref, response_measure, model, method}` held per triple, keyed on the probe as well as the modulator. RT04 (type and unit checker) enforces that alpha and beta are dimensionless and non-negative; RT05 (semantic validator) refuses a cooperativity record with no named probe (A45) and refuses to reuse one recorded against a synthetic agonist for the endogenous agonist without a declared transport assumption; RT07 (plan composer) caps the predicted effect of a modulator at the alpha·beta ceiling instead of extrapolating a dose-response; RT11 (monitor) classifies a plateau under rising modulator exposure as the expected saturation of this class rather than as loss of effect. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class is consumed by P018 MechanismMatched, because a modulator's asserted mechanism is incomplete without the sign and probe of its cooperativity, and by P007 ActionAdmissible, since escalation above the saturating modulator concentration is inadmissible on mechanistic grounds once the ceiling is declared [S8, high].

## 19. Executable check
`cooperativity_valid(record)` requires a modulator, a probe, a target, a response measure, a system, and at least one of alpha, beta or their product with the model named. It refuses a record that states alpha without naming the orthosteric probe; refuses to report alpha and beta separately when the fit identified only the product; refuses to extrapolate a shift beyond alpha·beta; and refuses to transfer a cooperativity to a different probe without an explicit transport declaration.

## 20. Falsifier
If a modulator's concentration-response shift of an orthosteric curve grew without bound in proportion to its concentration, with a unit-slope Schild plot and no plateau, the interaction would be competitive and the cooperativity account would be wrong for that pair. At class level: if alpha measured from binding and from functional shift were systematically unrelated across well-characterised pairs, the two-factor model would not describe the coupling.

## 21. Competency questions
- Given this modulator and the ligand actually present, is the net effect potentiation or inhibition, and what is its ceiling?
- Can a modulator effect measured with one agonist be carried over to the endogenous agonist?
- Is an observed plateau the saturation of the allosteric site or a loss of system responsiveness?

## 22. Axiom bindings
- A01 Contextualized identity: a cooperativity claim inherits the target, probe, system and response in which it was obtained.
- A34 Semantic determinacy: alpha and beta need declared dimensionless status and value domains, including the neutral value 1.
- A45 Reference contextuality: the factors are defined against a named orthosteric probe and preparation.
- A53 Scale binding: beta measured in a recombinant cell line is not automatically beta in intact tissue.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act and on anxiolytics (chapter and page to confirm); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter (edition and page to confirm); not opened in this session.
- S3: Christopoulos A, Changeux JP, Catterall WA, Fabbro D, Burris TP, Cidlowski JA, Olsen RW, Peters JA, Neubig RR, Pin JP, Sexton PM, Kenakin TP, Ehlert FJ, Spedding M and Langmead CJ, 2014, International Union of Basic and Clinical Pharmacology. XC. Multisite pharmacology: recommendations for the nomenclature of receptor allosterism and allosteric ligands, Pharmacological Reviews 66(4):918 to 947; not opened in this session.
- S4: Christopoulos A and Kenakin T, 2002, G protein-coupled receptor allosterism and complexing, Pharmacological Reviews 54(2):323 to 374; not opened in this session.
- S5: Kenakin T, 2005, New concepts in drug discovery: collateral efficacy and permissive antagonism, Nature Reviews Drug Discovery 4(11):919 to 927; cited for probe dependence of allosteric effects; pages not independently verified.
- S6: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58; cited for the contrast between a unit-slope Schild plot and a plateau.
- S7: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S8: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007 and P018.

## 24. Known gaps and limitations
Release finding: the definition names alpha and beta but does not say that the two are often identifiable only as a product, which is the commonest honest state of a fitted dataset; a record that follows the definition literally will overstate what was measured. Second finding: the definition says "reciprocal influence" without admitting the neutral case, yet Silent allosteric modulator BCSO:0570 in the same module requires alpha = beta = 1 to be a value of this quality; the record reads 1 as in range. Third: the parent is Quality while the bearer is a triple (modulator, probe, target), and nothing in the release obliges a quality to declare its bearer set, so A45 and the BCSOR:117 links do that work. Fourth: the three BCSOR:117 links to BCSO:0533, BCSO:0555 and BCSO:0545 all read "quality of", which is correct but loses the signed information; a relation such as "has sign" or "distinguishes" would carry it. No relation in this release expresses "is the limiting case of", which is what the alpha = 0 reduction to Competitive antagonism BCSO:0537 actually is, so that connection is prose only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
