---
id: BCSO:0568
label: Neutral antagonist
module: M20
parent: BCSO:0518
constraints: A01, A34, A45, A53
predicates: none
links:
  - BCSOR:120 BCSO:0550 | binds: the orthosteric site, which is what lets it exclude both agonists and inverse agonists
  - BCSOR:122 BCSO:0529 | acts at: the pharmacological target whose basal activity it leaves unchanged
  - BCSOR:018 BCSO:0538 | constrained by: the class is only distinguishable in a system with measurable constitutive activity
  - BCSOR:043 BCSO:0541 | interacts with: it blocks an inverse agonist as well as an agonist, which is its operational signature
  - BCSOR:111 BCSO:0636 | inhibits: it impedes agonist-driven signal transduction without altering the basal rate
---
# BCSO:0568 Neutral antagonist

## 1. Identity
ID BCSO:0568, label Neutral antagonist, module M20 Pharmacodynamics & Modulation, release parent BCSO:0518 Antagonist.
Release definition (RC-3.0 draft, Tier 3): "An antagonist that binds without changing basal target activity and so blocks both agonists and inverse agonists."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A role borne by a ligand at a target, defined by a value of efficacy rather than by a chemical property: zero efficacy, in a system where non-zero would be visible. The parent Antagonist BCSO:0518 fits; this class is the pure case the general word is often assumed to denote. [authoring judgment]

## 3. Scope and distinctions
An instance is one ligand at one target and pathway in a system with measurable basal activity, where the ligand changes neither the basal signal nor the direction of response and occupies the site: classical examples cited for this behaviour at particular receptors include some beta-adrenoceptor and opioid-receptor ligands, with the caveat that apparent neutrality is often a property of the assay rather than of the molecule [S1, high] [S2, moderate].
- Inverse agonist BCSO:0541: negative efficacy, lowering basal activity. The separating test needs constitutive activity; without it the two are indistinguishable, which is why so many agents were classified as neutral before constitutive activity was measurable [S2, moderate] [S3, high].
- Antagonist BCSO:0518: the genus, which in common usage covers inverse agonists too. This class is the strict reading.
- Silent allosteric modulator BCSO:0570: the allosteric counterpart, binding without changing orthosteric function but blocking other modulators. The two are structurally parallel and sit at different sites; naming them both "silent" or "neutral" in a profile would obscure the site distinction.
- Partial agonist BCSO:0528: small positive efficacy. In a low-reserve system a weak partial agonist is operationally indistinguishable from a neutral antagonist, and the distinction returns in a high-reserve system.
- Competitive antagonism BCSO:0537: the relation a neutral antagonist typically realises. The class here is the entity role, the other the process-level relation.
- Constitutive activity BCSO:0538: the system property that makes the class detectable at all.

## 4. Necessary conditions
- Zero efficacy at the target and pathway: occupancy produces no change in the proportion of active target states.
- Measurable constitutive activity in the system where the claim is made, or the claim is untestable (A45).
- Occupancy of a site mutually exclusive with the agonist's, so that the block is exerted by exclusion rather than by opposing signal.
- A declared pathway, since zero efficacy on one pathway does not entail zero on another at the same target (A53).

## 5. Required attributes
- `ligand_ref`, `target_ref`, `pathway`, `system_ref` with its measured basal activity, `basal_change` with confidence interval, `K_B` or pA2, `response_measure`, `constitutive_activity_detectable`, `method`, `source_ref`.

## 6. Connections
- is_a BCSO:0518 Antagonist (release parent).
- binds (BCSOR:120) BCSO:0550 Orthosteric site: occupancy of the endogenous agonist's site is what makes exclusion of both agonists and inverse agonists possible.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the agent's effect is initiated at the target whose basal activity it leaves unchanged.
- constrained by (BCSOR:018) BCSO:0538 Constitutive activity: the classification is only distinguishable where basal signalling is measurable, so the system property bounds the claim.
- interacts with (BCSOR:043) BCSO:0541 Inverse agonist: blocking an inverse agonist, and so restoring basal activity, is the operational signature that separates this class from inverse agonism.
- inhibits (BCSOR:111) BCSO:0636 Signal transduction: the agonist-driven part of transduction is impeded while the basal part is not.
- Incoming: Inverse agonist BCSO:0541 names this class in field 24 as the contrast that defines it operationally; Antagonist BCSO:0518 is the genus; Competitive antagonism BCSO:0537 is the relation it usually realises.

## 7. Domain profile bindings
Not warranted: drug terminologies classify antagonists by target and therapeutic use rather than by the sign of their efficacy, so no code distinguishes this class from an inverse agonist. [authoring judgment]

## 8. Physiological exemplar
Adrenoceptor blockade in a patient receiving a vasopressor. A ligand with zero efficacy at beta-1 occupies the receptor and prevents noradrenaline from acting there, while the receptor's own basal signalling continues at its unmodified rate; an inverse agonist at the same receptor would additionally reduce that basal rate, which is the mechanistic basis of the long-standing proposal that the two kinds of beta-blocker differ in their effects on receptor density and on withdrawal phenomena [S1, high] [S2, moderate]. In the shock exemplar the practical difference is in what happens at low sympathetic drive: under high endogenous catecholamine concentrations both kinds of blocker are surmountable competitors, and the difference between them is masked; it reappears when drive falls, which is also when basal activity is the larger part of the signal [S1, high] [authoring judgment]. The arterial pressure target that the infusion is titrated against is unchanged by which kind of blocker the patient is on, but the response to the infusion is not [S4, high].

## 9. Failure and pathophysiology
Detection failure is the characteristic one: in a recombinant system with low constitutive activity, or in tissue where basal signalling cannot be resolved, neutrality cannot be established, and an agent classified neutral there may be an inverse agonist elsewhere; the published reclassification of many antagonists as inverse agonists once constitutive activity became measurable is the historical record of exactly this [S2, moderate] [S3, high]. Pathway failure: an agent neutral on one pathway may be an inverse agonist on another at the same target, so a single label is unsafe for a biased ligand [S5, moderate]. Reserve failure: a weak partial agonist reads as neutral in a low-reserve preparation. The reasoning failure is to treat "antagonist" and "neutral antagonist" as synonyms when deciding whether blockade will change the resting state of a system.

## 10. Observables and measurement
Observable: the change in basal activity on adding the ligand to a system with measurable constitutive activity, expected to be zero within confidence, together with the ligand's ability to restore basal activity that an inverse agonist has lowered. Procedure: basal readout with and without the ligand, in a system whose constitutive activity has been demonstrated, for example by comparison with a receptor-free control or by reversal with an inverse agonist; affinity is estimated separately from competition or Schild analysis [S2, moderate] [S6, high]. Limits: a null result is only as strong as the system's constitutive activity and the assay's resolution; and because the claim is a null, it should be reported with the detectable effect size rather than as a bare "no change" [S3, high].

## 11. Temporal behaviour
Binding and block follow the ligand's association and dissociation kinetics, seconds to minutes for a small molecule, and the block tracks changes in agonist concentration continuously, as competitive block does [S1, high]. Over longer exposure the distinction from inverse agonism acquires a time course of its own: agents that reduce basal activity are associated with different receptor density changes over hours to days from those that do not, which is the mechanistic account offered for differences in upregulation and withdrawal behaviour [S2, moderate].

## 12. Clinical reasoning use
Question: will blocking this target change the system's resting state, or only its response to stimulation? A neutral antagonist answers "only the response", an inverse agonist answers "both". The error from ignoring the class is to expect a blocker to lower a basally driven output that it cannot touch, or conversely to attribute to blockade of endogenous agonist an effect that was reduction of constitutive signalling [S1, high] [S2, moderate].

## 13. Intervention and pharmacological evidence
The proposition that neutral antagonists and inverse agonists differ in their long-term effects on receptor density, and so in withdrawal and tolerance behaviour, is mechanistic and is the standard argument for caring about the distinction clinically [Evidence: mechanistic] [S2, moderate] [S1, high]. Where a neutral antagonist is used to reverse an agonist, as with opioid receptor blockade in toxicity, the relevant property is competition and duration rather than efficacy sign, which is why reversal practice is stated in terms of repeat dosing rather than in terms of neutrality [Evidence: expert consensus] [S7, high].

## 14. Non-biological realization
A guard that blocks signals but leaves baseline behaviour unchanged: a filter that drops an incoming instruction without altering the model's default output, as against one that also suppresses the default. The transferable property is the distinction between removing an input's effect and shifting the resting operating point, and the transferable caveat is that the two are indistinguishable in a deployment whose baseline is silent. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
In a two-state model with receptor in equilibrium between inactive R and active R*, let L = [R*]/[R] at baseline and let a ligand bind R and R* with dissociation constants K_R and K_R*. The ligand's efficacy sign is set by the ratio xi = K_R/K_R*: xi > 1 is agonism, xi < 1 inverse agonism, and xi = 1 neutrality, because equal affinity for both states leaves the active fraction unchanged at every occupancy. In the operational model the same statement is tau = 0 with K_D finite. The block itself remains competitive, DR = 1 + [B]/K_B, since exclusion does not depend on efficacy, so a neutral antagonist and an inverse agonist of equal affinity produce the same rightward shift of an agonist curve and differ only in where the curve's lower plateau sits [S3, high] [S6, high] [S8, high].

## 16. Parameters and ranges
- state-selectivity ratio that fixes the efficacy sign in a two-state model | xi | 1 for neutrality; above 1 agonism, below 1 inverse agonism | dimensionless | [S3, high]
- operational efficacy parameter of a neutral antagonist | tau | 0, with the dissociation constant finite | dimensionless | [S8, high]
- antagonist equilibrium dissociation constant, unaffected by the efficacy sign | K_B | per antagonist-target pair, in concentration units | mol/L | [S6, high]
- agonist dose ratio produced, identical to that of an equally potent inverse agonist | DR | 1 + [B]/K_B | dimensionless | [S6, high]
- change in basal activity on adding the ligand, the measured null that defines the class | E_max | zero within the assay's detectable effect size, reported with that size rather than as "no change" | percent of basal activity | [S3, high]
- mean arterial pressure target against which the blocked response is judged in septic shock | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
A classification derived from an efficacy record rather than stored on the drug: `is_neutral_antagonist(ligand, target, pathway, system)` is true only when a basal-change record for that system is null within a stated detectable effect size and the system's constitutive activity is demonstrated. RT04 (type and unit checker) enforces the dimensionless efficacy terms and requires the detectable effect size with any null (A34); RT05 (semantic validator) refuses a neutrality claim from a system with no demonstrated constitutive activity (A45) and refuses to transport the classification across pathways (A53); RT07 (plan composer) uses it to decide whether blockade will move a resting output or only a stimulated one; RT11 (monitor) does not attribute a fall in a basally driven output to an agent of this class. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class refines P018 MechanismMatched, since matching "blockade" to an agent requires the sign of its efficacy and not merely a target link, and it informs P002 Compensated and P003 StrainedCompensation, whose channel selection must know whether a blocked channel still carries its basal contribution [S9, high].

## 19. Executable check
`neutral_antagonist_valid(record)` requires the ligand, target, pathway, system, the measured basal activity, the basal change with its confidence interval, and evidence that constitutive activity is detectable in that system. It refuses a neutrality claim made in a system with no demonstrated constitutive activity; refuses a bare "no change" with no detectable effect size; refuses to carry the classification to another pathway or system without a declared transport assumption; and refuses to treat the classification as implying a weaker block than an inverse agonist of equal affinity.

## 20. Falsifier
If a ligand classified neutral were shown, in a system with well-characterised constitutive activity, to lower basal signalling reproducibly beyond assay noise, it would be an inverse agonist and the classification wrong for that pair. At class level: if no ligand anywhere left basal activity unchanged while still excluding agonists, the class would have no instances and the two-state account of a zero-efficacy ligand would be wrong.

## 21. Competency questions
- Will blocking this target change the resting output, or only the response to stimulation?
- Is this agent's apparent neutrality a property of the molecule or of the assay's basal activity?
- Does this blocker restore basal activity that another agent has suppressed?

## 22. Axiom bindings
- A01 Contextualized identity: the classification inherits the system, pathway and basal activity it was established in.
- A34 Semantic determinacy: a null result needs a declared detectable effect size and value domain to be checkable.
- A45 Reference contextuality: neutrality is defined against a measured basal activity in a named system.
- A53 Scale binding: neutrality on one pathway or in one preparation does not project to another.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, receptor states and the autonomic nervous system (chapter and page to confirm); not opened in this session.
- S2: Kenakin T, 2004, Efficacy as a vector: the relative prevalence and paucity of inverse agonism, Molecular Pharmacology 65(1):2 to 11; cited for the reclassification of antagonists as inverse agonists and for receptor-density arguments; pages not independently verified, graded moderate.
- S3: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606; cited for the two-state treatment and for the reporting of null efficacy.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Kenakin T, 2011, Functional selectivity and biased receptor signaling, Journal of Pharmacology and Experimental Therapeutics 336(2):296 to 302; cited for pathway-dependent efficacy sign; pages not independently verified.
- S6: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.
- S7: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; opioid pharmacology chapter, on reversal and repeat dosing (edition and page to confirm); not opened in this session.
- S8: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S9: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P002, P003 and P018.

## 24. Known gaps and limitations
Release finding: the definition states a null ("binds without changing basal target activity") without requiring that the system be capable of showing a change, which makes the class trivially satisfiable in any preparation with no measurable constitutive activity; A45 and the BCSOR:018 link to Constitutive activity BCSO:0538 carry that requirement here, and a release-level revision should put it in the definition. Second finding: the definition is pathway-silent, while a biased ligand can be neutral on one pathway and an inverse agonist on another at the same target. Third: this class and Silent allosteric modulator BCSO:0570 are structurally parallel at different sites, and nothing in the release relates them; a relation "is the allosteric counterpart of" does not exist, so the parallel is prose in field 3 of both records. Fourth: the class is a role defined by a parameter value (tau = 0), but the release has no mechanism for defining class membership by a parameter threshold, so the executable check has to do it; this is the same pattern as Full agonist BCSO:0560 with alpha = 1.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
