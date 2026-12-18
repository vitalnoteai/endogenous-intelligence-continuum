---
id: BCSO:0564
label: Intrinsic activity
module: M20
parent: Information content entity
constraints: A01, A34, A45, A53
predicates: none
links:
  - BCSOR:101 BCSO:0543 | derived from: the value is the ratio of two maximal effects measured in one system
  - BCSOR:103 BCSO:0517 | is about: the value describes one agonist at one target, pathway and response
  - BCSOR:102 BCSO:0521 | indicator of: within one system it is the working stand-in for efficacy
  - BCSOR:113 BCSO:0560 | defined against: the denominator is the maximal effect of a full agonist in the same system
  - BCSOR:027 BCSO:0571 | moderated by: the transducer ratio of the system decides what value a given ligand returns
  - BCSOR:066 BCSO:0213 | the value holds only in the preparation, pathway and response from which it came
---
# BCSO:0564 Intrinsic activity

## 1. Identity
ID BCSO:0564, label Intrinsic activity, module M20 Pharmacodynamics & Modulation, release parent Information content entity.
Release definition (RC-3.0 draft, Tier 3): "The maximal effect of a ligand expressed as a fraction of the maximal effect of a full agonist in the same system (Ariens alpha, 0 to 1); system-dependent."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
An information content entity: a ratio computed from two measured maxima, carrying the system in which both were measured. It is not a disposition, which is why Efficacy BCSO:0521 and Intrinsic efficacy BCSO:0565 are separate classes with different parents. The parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one ligand, one reference agonist, one target, one pathway, one response and one preparation, with a ratio: a partial beta-adrenoceptor agonist's alpha against noradrenaline for a cardiac rate response, or a partial opioid agonist's alpha against a full agonist for an analgesic readout [S1, high] [S2, high].
- Efficacy BCSO:0521: the disposition. Intrinsic activity is its operational, system-bound measurement, which is why two systems give one ligand two values.
- Intrinsic efficacy BCSO:0565: the system-independent property, stimulus per occupied target. Alpha mixes it with receptor density and amplification and is therefore not transportable.
- Full agonist BCSO:0560 and Partial agonist BCSO:0528: the roles that alpha = 1 and 0 < alpha < 1 constitute in the declared system.
- Maximal effect BCSO:0543: the two quantities the ratio is formed from.
- Stimulus-response coupling efficiency BCSO:0571: the system term that moves alpha between preparations without any change in the ligand.
- Receptor reserve BCSO:0557: large reserve pushes alpha towards 1 for ligands of modest efficacy, which is the main reason screening data overstate fullness.
- Potency BCSO:0530 and the half-maximal concentration: where the curve sits, not how high it goes. Alpha says nothing about either, and a high-alpha ligand can be far less potent than a low-alpha one.

## 4. Necessary conditions
- Two attained maxima in one preparation, the ligand's and the reference agonist's; without the reference the ratio has no denominator (A45).
- A named reference agonist, in practice the most efficacious available, usually the endogenous ligand.
- A single declared pathway, since a ligand can return different values on different pathways at one target.
- A declared system and response measure, which the definition itself demands with "in the same system" (A53).

## 5. Required attributes
- `ligand_ref`, `reference_agonist_ref`, `target_ref`, `pathway`, `response_measure`, `system_ref`, `alpha` with uncertainty, `both_maxima_attained`, `method`, `source_ref`.

## 6. Connections
- is_a Information content entity (upper level, not one of the 300).
- derived from (BCSOR:101) BCSO:0543 Maximal effect: the value is the quotient of two instances of that class measured in one preparation.
- is about (BCSOR:103) BCSO:0517 Agonist: the subject is the agonist whose maximum forms the numerator.
- indicator of (BCSOR:102) BCSO:0521 Efficacy: within one system alpha is the practical indicator of efficacy, and the distinction between indicator and indicated is exactly what keeps the two classes apart.
- defined against (BCSOR:113) BCSO:0560 Full agonist: the denominator is a full agonist's maximum in the same system, so the reference agonist is part of the value.
- moderated by (BCSOR:027) BCSO:0571 Stimulus-response coupling efficiency: the transducer ratio decides what alpha a given ligand returns, which is the formal content of "system-dependent".
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the preparation, pathway and response are the validity limits of the value.
- Incoming: Agonist BCSO:0517 and Partial agonist BCSO:0528 name this class as a wanted link in their field 24; Full agonist BCSO:0560 holds its membership condition in it.

## 7. Domain profile bindings
Not warranted: drug terminologies code agents and their therapeutic classes, not fitted efficacy ratios measured in a named preparation. [authoring judgment]

## 8. Physiological exemplar
Beta-adrenoceptor agonists in cardiac tissue. Against noradrenaline as the reference, a partial agonist such as a beta-blocker with intrinsic sympathomimetic activity returns an alpha well below 1 for the rate response, which is the quantitative statement of the mixed behaviour that makes such an agent an agonist when sympathetic tone is low and an antagonist when it is high [S1, high] [S2, high]. In the shock exemplar the number does practical work: in a patient on such an agent, a vasopressor infusion titrated towards a mean arterial pressure of 65 mmHg contends at the beta-1 receptor with a ligand that caps the rate response below the system maximum, so the heart-rate arm of the response is bounded by alpha while the alpha-1 vascular arm is not bounded at all [S3, high] [S1, high].

## 9. Failure and pathophysiology
System substitution is the characteristic failure: an alpha obtained in a recombinant cell line with high receptor expression is carried to intact tissue, where reserve is smaller, and the ligand that read as nearly full reads as clearly partial [S4, high]. Reference substitution is the second: two laboratories using different reference agonists report incomparable numbers under the same symbol [S5, high]. Pathway substitution is the third: a biased ligand returns a high alpha on one readout and a low one on another, so an unqualified value hides the divergence [S6, moderate]. The reasoning failure is to treat alpha as a molecular constant and rank agents by it across papers.

## 10. Observables and measurement
Observable: the ratio of the ligand's fitted upper asymptote to the reference agonist's, in one preparation, dimensionless, conventionally 0 to 1. Procedure: paired concentration-response curves carried to their plateaus in the same preparation on the same day, the reference agonist named, both fits reported with their intervals [S4, high] [S5, high]. Limits: the plateau must be observed rather than extrapolated; the value does not transport between preparations or pathways; and the convention that it lies between 0 and 1 is a convention, since super-agonism and negative efficacy both fall outside it [S5, high].

## 11. Temporal behaviour
A static parameter of a pair of curves, but unstable across the time scale of receptor regulation: with sustained agonist exposure, desensitization BCSO:0328 lowers functional target number, reserve falls and the measured alpha of a partial agonist falls with it, so the same ligand reclassifies over minutes to hours of continuous exposure [S1, high]. Reported values therefore state the exposure history of the preparation.

## 12. Clinical reasoning use
Question: how much of the achievable response can this agent deliver in this tissue, and will it cap the response if a stronger agonist is also present? Alpha answers both, within the system it was measured in. The error from ignoring the class is to carry a laboratory ratio into a patient as though it were a property of the molecule, and to be surprised when an agent that behaved as an agonist at rest behaves as an antagonist under high endogenous drive [S1, high] [S2, high].

## 13. Intervention and pharmacological evidence
The clinical behaviour of partial agonists, agonist at low tone and antagonist at high tone, follows from alpha together with reserve, and is the standard mechanistic account of agents with intrinsic sympathomimetic activity and of partial opioid agonists [Evidence: mechanistic] [S1, high] [S2, high]. The practical rule that alpha must be reported with its reference agonist and preparation is an IUPHAR nomenclature recommendation rather than a trial result [Evidence: expert consensus] [S5, high].

## 14. Non-biological realization
The normalised ceiling of an input's effect relative to the strongest known input in the same system: a prompt or control signal whose best attainable output is a stated fraction of the best any input achieves on that deployment, with the fraction changing when the deployment's amplification changes. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
alpha = E_max,ligand / E_max,reference, both measured in one preparation. In the operational model with E = E_max·tau·[A]/(K_D + [A](1 + tau)), the ligand's own maximum is E_max·tau/(1 + tau), so alpha = [tau/(1 + tau)]·[(1 + tau_ref)/tau_ref]; since tau = R_total·epsilon/K_E contains the system's receptor density and transducer function as well as the ligand's intrinsic efficacy epsilon, alpha rises towards 1 as R_total rises with the ligand unchanged. This is the formal statement of the definition's "system-dependent" clause, and it is why alpha is an indicator of efficacy and not a measure of it [S4, high] [S5, high].

## 16. Parameters and ranges
- intrinsic activity of the ligand against the named reference agonist | alpha | 0 to 1 by convention; 1 full, 0 no agonism; values outside the range indicate super-agonism or negative efficacy | dimensionless | [S5, high]
- transducer ratio of the ligand in the declared system | tau | alpha = [tau/(1+tau)]·[(1+tau_ref)/tau_ref] | dimensionless | [S4, high]
- maximal effect of the ligand, the numerator of the ratio | E_max | plateau of the declared response measure in that preparation | response units of the declared measure | [S4, high]
- agonist dissociation constant, which alpha does not constrain | K_D | per ligand-target pair, in concentration units | mol/L | [S4, high]
- mean arterial pressure target against which the capped response is judged in septic shock | MAP_target | 65 | mmHg | [S3, high]

## 17. Computational realization
An `IntrinsicActivity` measurement record `{ligand_ref, reference_agonist_ref, target_ref, pathway, response_measure, system_ref, alpha, uncertainty, maxima_attained, method}`, keyed on the system and the reference, never stored as a property of the drug. RT04 (type and unit checker) enforces a dimensionless bounded value with uncertainty (A34); RT05 (semantic validator) refuses alpha with no reference agonist or no system (A45), and refuses to transport it between preparations or pathways without a declared transport assumption (A53); RT07 (plan composer) caps the predicted response of a partial agonist at alpha times the system maximum; RT11 (monitor) re-derives the expected cap when the preparation's functional target number is believed to have fallen. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class supplies P018 MechanismMatched with the quantity that distinguishes an activating from a capping agent at a target, and P007 ActionAdmissible with the test of whether a required response magnitude is reachable with the agent proposed; it also informs P017 ReassessmentRequired, since a response plateau at alpha times the maximum is the expected ceiling and not a nonresponse [S7, high].

## 19. Executable check
`intrinsic_activity_valid(record)` requires ligand, reference agonist, target, pathway, response measure, system, and the value with its uncertainty, with both maxima attained. It refuses a value computed from an extrapolated plateau; refuses a value with no named reference agonist; refuses to compare values from different preparations or pathways; and refuses a value outside 0 to 1 unless super-agonism or inverse agonism is declared explicitly.

## 20. Falsifier
If a ligand's intrinsic activity measured against one reference agonist in one preparation were found to be reproducible across preparations with widely different receptor densities, the system-dependence the definition asserts would be wrong for that ligand. At class level: if alpha and independently measured intrinsic efficacy ranked a set of ligands identically in every preparation, the distinction between this class and BCSO:0565 would do no work.

## 21. Competency questions
- What fraction of the attainable response can this agent produce in this tissue?
- Will this agent cap the response of a stronger agonist that is also present?
- Can an intrinsic activity measured in a cell line be used for this patient's tissue?

## 22. Axiom bindings
- A01 Contextualized identity: the value inherits the preparation, pathway and response measure it was obtained in.
- A34 Semantic determinacy: a dimensionless bounded value with declared conventions for out-of-range cases is required for validation.
- A45 Reference contextuality: the reference agonist and preparation are constitutive of the value, not metadata about it.
- A53 Scale binding: a ratio obtained in a cell line is not the ratio in intact tissue, and must not be projected across scales.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, partial agonism and the autonomic nervous system (chapter and page to confirm); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics, adrenergic and opioid chapters (edition and page to confirm); not opened in this session.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S5: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S6: Kenakin T, 2011, Functional selectivity and biased receptor signaling, Journal of Pharmacology and Experimental Therapeutics 336(2):296 to 302; cited for pathway-dependent values; pages not independently verified.
- S7: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: the definition bounds the value to 0 to 1, which excludes super-agonism (alpha above 1) and inverse agonism (negative values); both are real and both are representable in the same operational model, so the record treats the range as a convention and requires an explicit declaration for out-of-range values. Second finding: the definition attributes the term to Ariens but does not say that the denominator must be a full agonist in the same preparation on the same occasion; without that, two values under one symbol are not comparable, and A45 carries the obligation here. Third: the class is an information content entity while Efficacy BCSO:0521 is a disposition and Intrinsic efficacy BCSO:0565 inherits from it; the three-way relationship is correct but there is no relation in this release for "is the operational measure of", so BCSOR:102 indicator of carries it. Fourth: pathway dependence is absent from the definition although Biased agonist BCSO:0535 requires it, so a profile that stores one alpha per ligand-target pair will be wrong for biased ligands.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
