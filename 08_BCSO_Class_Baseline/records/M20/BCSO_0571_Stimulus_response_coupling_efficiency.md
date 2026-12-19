---
id: BCSO:0571
label: Stimulus-response coupling efficiency
module: M20
parent: Quality
constraints: A01, A34, A45, A53
predicates: none
links:
  - BCSOR:117 BCSO:0636 | quality of: the efficiency is a quality of the signal transduction that converts target activation into response
  - BCSOR:026 BCSO:0651 | mediated by: downstream amplification is the mechanism that gives the coupling its efficiency
  - BCSOR:097 BCSO:0557 | coupled to: reserve is what a high transducer ratio produces, so the two are two readings of one quantity
  - BCSOR:025 BCSO:0530 | contributes to: the half-maximal concentration falls below the dissociation constant in proportion to it
  - BCSOR:025 BCSO:0564 | contributes to: it decides what intrinsic activity a given ligand returns in a given system
  - BCSOR:018 BCSO:0543 | constrained by: the system maximum is the ceiling the coupling delivers to and cannot raise
---
# BCSO:0571 Stimulus-response coupling efficiency

## 1. Identity
ID BCSO:0571, label Stimulus-response coupling efficiency, module M20 Pharmacodynamics & Modulation, release parent Quality.
Release definition (RC-3.0 draft, Tier 3): "The efficiency with which target activation is converted into a system response, expressed in the operational model as the transducer ratio tau."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A quality of a system, or more precisely of a target-system-response triple: it is what remains of a response model when the ligand's own properties are removed. The parent Quality fits. The class is the system-side partner of Intrinsic efficacy BCSO:0565, and the pair is the main reason pharmacodynamic knowledge can be transported at all. [authoring judgment]

## 3. Scope and distinctions
An instance is one target, one pathway, one response measure and one system, with tau stated for a named ligand: the coupling of alpha-1 adrenoceptor activation to contraction in a conduit artery, or of beta-1 activation to heart rate in cardiac tissue [S1, high] [S2, high].
- Intrinsic efficacy BCSO:0565: the ligand-side factor. tau = R_total·epsilon/K_E contains both, so a tau is never a pure system quantity either; it is ligand-specific through epsilon and system-specific through R_total and K_E, and a record must say which ligand it was fitted for.
- Receptor reserve BCSO:0557: the same arithmetic read as spare targets. Reserve exists when tau > 1, and f_occ at the maximal response is 1/(1 + tau); the two classes are not duplicates, since one is a quality of the coupling and the other a reserve relative to a demand, but a profile should compute one from the other and never store both independently.
- Signal amplification BCSO:0651: the mechanism. Efficiency is the resulting quality and is measured in response per unit stimulus, not in cascade steps.
- Gain BCSO:0312: the control-theoretic class this is the pharmacological case of; keeping them distinct avoids importing loop assumptions into an open-loop concentration-response description.
- Efficacy BCSO:0521 and Intrinsic activity BCSO:0564: tau is what converts the one into the other, so the three classes form the ligand, the conversion and the observation.
- Maximal effect BCSO:0543: the ceiling; tau decides how close a given stimulus comes to it, not where it is.

## 4. Necessary conditions
- A transduction path between target activation and the declared response; with none, the class has no bearer.
- A declared response measure, since the same target coupled to two readouts has two efficiencies (A45).
- A named ligand for the fitted value, because tau carries that ligand's intrinsic efficacy.
- A declared system and scale, since efficiency is the property that differs most between a cell line and intact tissue (A53).

## 5. Required attributes
- `target_ref`, `pathway`, `response_measure`, `system_ref`, `ligand_ref` for the fit, `tau` with uncertainty, `R_total` where known, `K_E` where identified, `method`, `measurement_time`, `source_ref`.

## 6. Connections
- is_a Quality (upper level, not one of the 300).
- quality of (BCSOR:117) BCSO:0636 Signal transduction: the bearer is the transduction path whose efficiency this quality states.
- mediated by (BCSOR:026) BCSO:0651 Signal amplification: amplification in the cascade is what makes the efficiency high, so the mechanism sits under the quality.
- coupled to (BCSOR:097) BCSO:0557 Receptor reserve: reserve is the same quantity read as spare targets, with f_occ at the ceiling equal to 1/(1 + tau).
- contributes to (BCSOR:025) BCSO:0530 Potency: EC50 = K_D/(1 + tau), so potency is displaced from affinity in proportion to the efficiency.
- contributes to (BCSOR:025) BCSO:0564 Intrinsic activity: a ligand's alpha rises towards 1 as tau rises, which is the formal content of calling alpha system-dependent.
- constrained by (BCSOR:018) BCSO:0543 Maximal effect: the coupling delivers a response towards a ceiling it cannot raise.
- Incoming: Receptor reserve BCSO:0557 names this class in field 24 as the tau-bearing class proper; Full agonist BCSO:0560, Intrinsic activity BCSO:0564 and Intrinsic efficacy BCSO:0565 all depend on it for their system term.

## 7. Domain profile bindings
Not warranted: no clinical or standards terminology codes a fitted system coupling parameter for a target and response pair. [authoring judgment]

## 8. Physiological exemplar
Vascular smooth muscle under alpha-1 adrenergic stimulation. The coupling from receptor activation through Gq, phospholipase C, inositol trisphosphate and calcium to myosin light-chain phosphorylation is efficient enough that the contractile maximum is reached well below full occupancy, which is why the half-maximal concentration for contraction sits below the agonist's dissociation constant and why partial loss of receptors shifts the curve before it lowers the ceiling [S1, high] [S3, moderate]. Clinically, in septic shock with the infusion titrated towards a mean arterial pressure of 65 mmHg [S4, high], the quantity that changes is usually this one and not affinity: acidosis, hypoxia, inflammatory signalling and receptor uncoupling reduce the response obtained per unit of target activation, so the same occupancy yields less vasoconstriction and the infusion rate required rises without the drug having changed [S1, high] [S2, high]. The pressor case test for this baseline needed exactly this parameter as a number and had to fall back on a synthetic value, which is why the record gives a worked exemplar row in field 16.

## 9. Failure and pathophysiology
Efficiency falls by several routes with one signature: more drug for the same effect, then a falling ceiling once reserve is spent. Receptor uncoupling by phosphorylation and arrestin binding, loss of downstream signalling capacity, substrate or energy limitation in the effector, and acidosis all reduce it [S1, high] [S2, high]. The dangerous property is that the first phase looks like a dosing problem: the curve shifts, the target is still reachable, and nothing in the observation says that a margin is being spent, which is the same shift-then-depress pattern the baseline records for compensation and decompensation elsewhere [S5, moderate]. Identifiability failure is the modelling counterpart: tau and K_D are not separable from a single response curve, so a reported tau without a method is not a measurement [S6, high].

## 10. Observables and measurement
Not directly observable. Estimated by fitting the operational model to concentration-response data with an independent affinity estimate; by partial irreversible receptor inactivation, which changes R_total and so tau in a controlled way; or by comparing the half-maximal concentration with a measured dissociation constant, since K_D/EC50 = 1 + tau. Dimensionless [S6, high] [S7, moderate]. Limits: every estimate is model-dependent and ligand-specific; a value from a recombinant system with high expression is not transportable to tissue; and the estimate drifts with the exposure history of the preparation [S6, high] [S1, high].

## 11. Temporal behaviour
The quality changes on the time scale of the system, not of the drug: minutes for receptor phosphorylation and uncoupling, tens of minutes to hours for internalisation, hours to days for changes in receptor number or effector capacity [S1, high]. This is the practical signature that separates a fall in coupling efficiency from a fall in exposure: exposure changes track infusion and clearance, coupling changes track the regulatory time scales and do not reverse when the rate is raised [S1, high] [S2, high].

## 12. Clinical reasoning use
Question: is the limit on response how much is bound, or what binding achieves here? The class is the second term, and it is the one that moves in critical illness. The error from ignoring it is the classic escalation error: raising exposure against a falling coupling, which adds off-target effect without adding response, and missing that a shifting dose requirement is a system signal rather than a dosing signal [S1, high] [S2, high].

## 13. Intervention and pharmacological evidence
The operational model's separation of system coupling from ligand efficacy is the mechanistic basis for predicting that an agent behaves as a full agonist in a highly coupled tissue and as an antagonist in a weakly coupled one, and for reading a response plateau as efficiency loss rather than as inadequate exposure [Evidence: mechanistic] [S6, high] [S1, high]. In shock care, guideline practice titrates to a pressure target and recommends reassessment rather than indefinite escalation when the target is not met, which is the clinical form of the same reasoning without naming the parameter [Evidence: guideline] [S4, high].

## 14. Non-biological realization
The downstream amplification factor between a module's activation and observable behaviour: how much of a given internal activation shows up at the output, so that the same control signal produces a large change in one deployment and almost none in another whose downstream stages are saturated or lossy. The transferable property is that the input's effectiveness is a property of the stack, which is why a control gain measured on one deployment does not transfer. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Operational model: E = E_max · tau·[A] / (K_D + [A](1 + tau)), with tau = R_total·epsilon/K_E, where R_total is the functional target density, epsilon the ligand's intrinsic efficacy and K_E the concentration of activated complexes giving half-maximal response. Consequences used throughout this module: the observed half-maximal concentration is EC50 = K_D/(1 + tau); the observed maximum is E_max·tau/(1 + tau); the occupancy at the maximal response is 1/(1 + tau), so reserve is tau/(1 + tau); and the fraction of targets that can be lost before the ceiling falls is approximately 1 - 1/tau. tau >> 1 is a strongly coupled system, tau of order 1 weakly coupled, tau = 0 uncoupled [S6, high] [S8, high].

## 16. Parameters and ranges
- transducer ratio for the named ligand in the declared system | tau | greater than 1 indicates reserve; much greater than 1 in strongly amplified tissue; 0 when uncoupled | dimensionless | [S6, high]
- occupancy at which the maximal response is reached | f_occ | 1/(1 + tau) | dimensionless | [S6, high]
- ratio of the dissociation constant to the observed half-maximal concentration, the usual estimator | K_D/EC50 | 1 + tau; equals 1 in an uncoupled system | dimensionless | [S6, high]
- half-maximal effective concentration implied by the coupling | EC50 | K_D/(1 + tau) | mol/L | [S6, high]
- system maximal effect, which the coupling approaches and cannot exceed | E_max | observed maximum is E_max·tau/(1 + tau) | response units of the declared measure | [S6, high]
- worked exemplar: transducer ratio for a strongly coupled vascular contractile response, as used in this baseline's pressor case when no fitted value is available | tau | about 10, giving f_occ of about 0.09 and an EC50 about elevenfold below K_D | dimensionless | [authoring judgment]
- mean arterial pressure target against which the vascular response is judged in septic shock | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
A `CouplingEfficiency` record `{target_ref, pathway, response_measure, system_ref, ligand_ref, tau, uncertainty, R_total, K_E, method, measurement_time}` held per system and read by the dose-response block. RT04 (type and unit checker) keeps tau dimensionless and requires the ligand it was fitted for (A34); RT05 (semantic validator) refuses a tau with no method, refuses to use one fitted in a cell line for intact tissue without a transport declaration (A53), and refuses to treat a stored tau as current when the exposure history indicates regulation (A45); RT07 (plan composer) computes EC50 from K_D and tau rather than storing both, and declares a response target unreachable when the implied maximum is below it; RT11 (monitor) attributes a rising exposure requirement at a stable target to a falling tau and raises a margin-spending flag rather than a dosing flag; RT09 (assurance kernel) treats that flag as a reason to reassess rather than to escalate. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class is required by P005 ReserveAdequate, since receptor-level reserve is computed from it; by P017 ReassessmentRequired, because a falling coupling is the mechanism behind nonresponse at adequate exposure; and by P002 Compensated and P003 StrainedCompensation, whose reading of a preserved output depends on knowing whether a margin in the coupling is being spent [S9, high].

## 19. Executable check
`coupling_efficiency_valid(record)` requires the target, pathway, response measure, system, the ligand the value was fitted for, the value with uncertainty, and the method. It refuses a tau fitted from a single response curve with no independent affinity estimate or inactivation step; refuses a tau with no named ligand, since the parameter is not ligand-free; refuses to use a value across systems or scales without a declared transport assumption; and refuses to report reserve and coupling efficiency as independent measurements when one was computed from the other.

## 20. Falsifier
If, in a system where an agonist's dissociation constant has been measured independently, the half-maximal concentration for the response equalled that constant while a substantial fraction of receptors could be removed without lowering the maximum, the relation EC50 = K_D/(1 + tau) would be contradicted and the operational account of coupling wrong for that system. At class level: if the exposure needed for a given response never changed under conditions known to uncouple receptors, the class would not describe anything that varies.

## 21. Competency questions
- Is the limit on this patient's response occupancy or conversion?
- How far can functional target number fall before the attainable maximum drops?
- Does a rising exposure requirement at a stable response reflect clearance, coupling, or exposure error?

## 22. Axiom bindings
- A01 Contextualized identity: the value inherits the system, pathway, response measure and ligand it was fitted with.
- A34 Semantic determinacy: tau needs a declared dimensionless status and a stated method, or it cannot be validated or reused.
- A45 Reference contextuality: the preparation and its exposure history are the reference context of the value.
- A53 Scale binding: coupling measured in a cell line is not coupling in an intact vascular bed and must not be projected across scales.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, spare receptors and desensitization (chapter and page to confirm); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and adrenergic agonists chapters (edition and page to confirm); not opened in this session.
- S3: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Research 3:21 to 55; page range not independently verified, graded moderate.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: BCSO-UBSRL development baseline, haemorrhage case run lesson: an unchanged output does not show an intact margin, recorded in AUTHORING_BRIEF.md, and the RC-3.0 Tier 1 gate report on the pressor and beta-blocker case, reports/case_pressor_betablocker_shock.md.
- S6: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S7: Kenakin T, 2009, A Pharmacology Primer: Theory, Applications and Methods, 3rd edition, Academic Press; chapters on the operational model and on estimating system parameters (edition and page to confirm); not opened in this session, graded moderate.
- S8: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S9: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P002, P003, P005 and P017.

## 24. Known gaps and limitations
Release finding: the definition calls tau an efficiency of the system, but tau is not a pure system quantity, since it contains the ligand's intrinsic efficacy through epsilon; a record that stores one tau per system will be wrong as soon as a second ligand is considered, and this record therefore requires the ligand in the attributes. A release-level fix would define the class as a quality of a target-system-response-ligand quadruple, or define the pure system factor R_total/K_E as the class and leave tau derived. Second finding: this class and Receptor reserve BCSO:0557 are two readings of one arithmetic, and nothing in the release says which is primary; the records agree that reserve should be computed from tau, but a profile could store both and drift. Third: the class is Tier 3 while Receptor reserve BCSO:0557 is Tier 2 and Gain BCSO:0312 is Tier 1, so the quantity that the Tier 1 and Tier 2 records both need sits below them in scope; the Tier 1 gate's pressor case test found exactly this and had to use a synthetic value, which is why field 16 here carries an explicit authoring-judgment exemplar row. Fourth: no relation in this release expresses "is the pharmacological case of", so the link to Gain BCSO:0312 is prose in field 3 rather than a link.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
