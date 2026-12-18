---
id: BCSO:0521
label: Efficacy
module: M20
parent: Disposition
constraints: A01, A34, A45, A53
predicates: none
links:
  - BCSOR:005 BCSO:0636 | efficacy is realized in signal transduction: it is what converts occupancy into a state change
  - BCSOR:025 BCSO:0530 | efficacy contributes to potency, so a weaker-binding agonist can be more potent than a tighter one
  - BCSOR:027 BCSO:0312 | moderated by: system gain decides how much of a given stimulus appears as response
  - BCSOR:018 BCSO:0520 | constrained by: the upper asymptote of a concentration-response curve bounds the efficacy observable in that system
---
# BCSO:0521 Efficacy

## 1. Identity
ID BCSO:0521, label Efficacy, module M20 Pharmacodynamics & Modulation, frozen parent Disposition.
Frozen definition: "The disposition of a ligand to change target behaviour so that a response follows binding; agents at equal occupancy differ in efficacy (IUPHAR)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A disposition of a ligand-target pair, realized in the target's state change. Like affinity it is relational; unlike affinity it is only observable through a response, so every measured value is partly a property of the measuring system. Parent Disposition fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the stimulus-generating capacity of one ligand at one target: noradrenaline at alpha-1 adrenoceptors has high positive efficacy; metoprolol at beta-1 has essentially none; an inverse agonist has negative efficacy.
- Affinity BCSO:0516: how much binds. Agents at equal occupancy differ in efficacy, which is the definition's own distinction [S1, high].
- Potency BCSO:0530: where the curve sits on the concentration axis; it mixes affinity, efficacy and amplification.
- Maximal effect (Emax, BCSO:0543, Tier 2): the realized ceiling in a system, which is efficacy filtered through that system's gain and receptor number.
- Intrinsic efficacy (BCSO:0565, Tier 3): efficacy expressed per occupied target, the system-independent form.
- Clinical "efficacy" in trials: whether a treatment works under ideal conditions. That is a different concept and is handled under Expected response BCSO:0147 and Outcome realization BCSO:0233; conflating the two is the commonest error with this word [S1, high].

## 4. Necessary conditions
- Binding, since efficacy is defined as what follows it. Zero binding leaves efficacy undefined rather than zero.
- A target capable of more than one functional state. If the target has no state change available, no ligand has efficacy at it.
- A declared system and response measure, because the realized value depends on receptor number and coupling (A45, A53).

## 5. Required attributes
- `ligand_ref`, `target_ref`, `response_measure`, `tau` (operational efficacy) or `intrinsic_activity` (alpha) with the reference agonist named, `system_ref` (preparation, tissue, cell line), `pathway` where the target signals through more than one, `sign` (positive, zero, negative).

## 6. Connections
- is_a Disposition (upper level, not one of the 300).
- realized in (BCSOR:005) BCSO:0636 Signal transduction: efficacy appears as the conversion of a bound complex into a receiver state change.
- contributes to (BCSOR:025) BCSO:0530 Potency: higher efficacy moves the half-maximal concentration leftward at constant affinity.
- moderated by (BCSOR:027) BCSO:0312 Gain: the same stimulus gives a larger response in a high-gain system, which is why Emax is not efficacy.
- constrained by (BCSOR:018) BCSO:0520 Concentration-response relationship: what can be read about efficacy in a given experiment is bounded by that curve's asymptote.
- Incoming: Agonist BCSO:0517, Partial agonist BCSO:0528 and Antagonist BCSO:0518 are distinguished by it; Modulation BCSO:0525 depends on it.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes a ligand-target disposition, and the word "efficacy" in regulatory vocabularies denotes trial benefit, so binding a code here would import the wrong concept. [authoring judgment]

## 8. Physiological exemplar
Noradrenaline at vascular alpha-1 adrenoceptors in septic shock: at the occupancy reached during an infusion titrated to a mean arterial pressure of 65 mmHg [S2, high], its positive efficacy produces Gq-coupled signalling, rising intracellular calcium and vasoconstriction, raising systemic vascular resistance [S1, high] [S3, high]. In the same patient, a beta-1 antagonist occupies cardiac beta-1 receptors with no efficacy of its own, so the heart-rate and contractility arm of both the infusion and the baroreflex is attenuated while the vascular arm is not [S1, high] [S4, moderate].

## 9. Failure and pathophysiology
Efficacy falls with uncoupling: after sustained agonist exposure, receptor phosphorylation, arrestin binding and internalisation reduce the stimulus per occupied receptor, which is desensitization BCSO:0328 and the mechanistic basis of vasopressor tachyphylaxis [S1, high]. It is also reduced downstream: in acidosis and severe hypoxia, catecholamine responsiveness falls although binding is unchanged, so the same occupancy yields less vasoconstriction [S3, moderate]. The reasoning failure is to escalate dose when the limit is efficacy rather than occupancy, because above saturating occupancy more drug adds only off-target exposure [S1, high].

## 10. Observables and measurement
Efficacy is never measured directly. It is estimated as intrinsic activity alpha (the agent's Emax as a fraction of a full agonist's Emax in the same system, 0 to 1, dimensionless), or as the operational parameter tau fitted by the Black-Leff model, or by the Furchgott method using partial irreversible receptor inactivation to separate KA from efficacy [S5, high] [S6, moderate]. Limits: alpha is system-dependent and cannot be transported between preparations; tau is separable from KA only with a model fit and an adequate concentration range [S5, high].

## 11. Temporal behaviour
As a disposition, efficacy has no duration of its own, but its realization does: seconds for ion-channel coupling, tens of seconds to minutes for G-protein-coupled vasoconstriction, minutes to hours for transcriptional responses [S1, high]. Its magnitude drifts on the time scale of receptor regulation: minutes (phosphorylation and uncoupling) to hours (internalisation) to days (downregulation) [S1, high].

## 12. Clinical reasoning use
Question: is this patient's limited response a question of how much is bound or of what binding achieves? Dose escalation addresses the first and not the second. Ignoring the class produces the two classic errors: treating a high-affinity blocker as a strong drug, and reading a ceiling effect as inadequate dosing. In shock, a plateau of response to a vasopressor at high dose points to efficacy loss (uncoupling, acidosis, depleted downstream capacity) rather than to inadequate occupancy [S1, high] [S3, moderate].

## 13. Intervention and pharmacological evidence
The operational model gives the quantitative basis for predicting that a partial agonist behaves as an agonist in a high-reserve tissue and as an antagonist in a low-reserve one, which is the standard explanation of the mixed behaviour of beta-blockers with intrinsic sympathomimetic activity [Evidence: mechanistic] [S5, high] [S1, high]. Clinically, correcting severe acidosis is recommended alongside vasopressor therapy partly on the mechanistic argument that responsiveness is impaired, though direct outcome evidence for pH correction as a means to restore catecholamine response is weak [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
The per-unit behavioural change produced by a steering input, as distinct from how strongly that input matches: two control vectors can occupy the same channel and one changes the model's output while the other does nothing. Mapping kind: heuristic; TM0. [authoring judgment]

## 15. Mathematical representation
Classical: response E = alpha · f_occ · Emax,system, where alpha is intrinsic activity. Operational (Black and Leff): E = Emax · tau · [A] / (KA + [A](1 + tau)), where tau = R_total/K_E is the efficacy parameter combining receptor density with the transducer function, so the observed half-maximal concentration is EC50 = KA/(1 + tau) and the observed maximum is Emax·tau/(1 + tau). A full agonist is tau >> 1, a partial agonist tau of order 1, a neutral antagonist tau = 0, an inverse agonist tau < 0 in a system with constitutive activity [S5, high] [S1, high].

## 16. Parameters and ranges
- operational efficacy parameter | tau | >> 1 full agonist; about 1 to 10 partial agonist; 0 neutral antagonist; negative for inverse agonism | dimensionless | [S5, high]
- intrinsic activity relative to a named full agonist | alpha | 0 to 1 | dimensionless | [S1, high]
- agonist dissociation constant separated from efficacy in the operational model | K_A | per ligand-target pair, in concentration units | mol/L | [S5, high]
- observed half-maximal concentration implied by the model | EC50 | K_A/(1 + tau) | mol/L | [S5, high]
- observed system maximum implied by the model | E_max,obs | E_max · tau/(1 + tau) | response units of the declared measure | [S5, high]
- noradrenaline infusion range over which the alpha-1 response is titrated (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | D_NA | 0.01 to 1 | microgram/kg/min | [authoring judgment]

## 17. Computational realization
An `Efficacy` parameter record `{ligand_ref, target_ref, pathway, tau, alpha, reference_agonist, system_ref, method, source_ref}` attached to the pair, not to the drug. RT04 (type and unit checker) enforces that alpha is dimensionless and bounded and that tau is dimensionless; RT05 (semantic validator) refuses an alpha asserted without a named reference agonist and system (A45), and refuses to transport a system-specific alpha to another system without an explicit transport declaration (A53); RT07 uses tau and KA in the operational model to predict response from exposure; RT11 (monitor) flags a response plateau below the modelled Emax as a candidate efficacy-loss event rather than an exposure problem. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. Efficacy is required by P018 MechanismMatched whenever the mechanism asserted is activation or blockade: a target link with no efficacy claim does not distinguish an agonist from a blocker, and so cannot satisfy the predicate's requirement that target and rationale be explicitly linked [S8, high]. It also informs P017 ReassessmentRequired, because a response outside the expected magnitude at adequate exposure is an efficacy question.

## 19. Executable check
`efficacy_valid(record)` requires a named pair, a response measure, a system, and either alpha with a reference agonist or tau with the model used. It refuses alpha outside 0 to 1 unless the record declares an inverse-agonist or superagonist case explicitly; refuses to equate a clinical trial efficacy estimate with this class; refuses to compute a predicted response from tau without KA; and refuses to carry alpha across preparations without a declared transport assumption.

## 20. Falsifier
If two ligands produced identical responses at every matched occupancy in the same system, across a range of occupancies, they would not differ in efficacy and the class would have no work to do for that pair. At class level: if partial irreversible receptor inactivation never dissociated the concentration-response midpoint from the affinity constant in any system, the efficacy-amplification picture would be wrong.

## 21. Competency questions
- Will raising the dose increase the response, or is this agent at its ceiling in this system?
- Is this agent an activator, a blocker or an inverse agonist at this target and pathway?
- Has efficacy fallen over time at constant exposure, pointing to desensitization rather than to a dosing error?

## 22. Axiom bindings
- A01 Contextualized identity: an efficacy claim inherits the system and response measure in which it was obtained.
- A34 Semantic determinacy: alpha and tau need declared value domains and dimensionless status for validation.
- A45 Reference contextuality: intrinsic activity is relative to a named reference agonist in a named preparation.
- A53 Scale binding: efficacy measured in a cell line is not automatically the efficacy in an intact vascular bed.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, partial agonism and desensitization (chapter and page to confirm); not verified online in this pass.
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and adrenergic agonists chapters (edition and page to confirm); not verified online in this pass.
- S4: Baker JG, 2005, The selectivity of beta-adrenoceptor antagonists at the human beta1, beta2 and beta3 adrenoceptors, British Journal of Pharmacology 144(3):317 to 322; individual constants not independently re-verified for this record.
- S5: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S6: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Research 3:21 to 55; page range not independently verified.
- S8: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P017 and P018.

## 24. Known gaps and limitations
Release finding: the label "Efficacy" collides with the regulatory and trial sense of the word, which BCSO also needs; the record has to spend a distinction on it, and a later release should consider "pharmacological efficacy" as the label or an explicit homonym split, as was done elsewhere in this expansion. The definition does not mention negative efficacy, although inverse agonism (BCSO:0541, Tier 2) is defined in the same module and requires it; the record reads the definition as permitting a signed value. Intrinsic efficacy BCSO:0565, the system-independent form that makes transport between systems possible, sits at Tier 3 while this class is Tier 1, so the transportable version of the concept is out of scope here. Wanted links: BCSOR:001 BCSO:0565 Intrinsic efficacy, Tier 3; BCSOR:027 BCSO:0557 Receptor reserve, Tier 2; BCSOR:117 BCSO:0543 Maximal effect, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
