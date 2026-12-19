---
id: BCSO:0331
label: Cross-tolerance
module: M05
parent: BCSO:0076
constraints: A07, A20, A45
predicates: none
links:
  - BCSOR:026 BCSO:0529 | mediated by: the shared pharmacological target or pathway is what carries tolerance from one agent to the other
  - BCSOR:111 BCSO:0147 | inhibits: the response expected from a standard dose of the substitute agent is not obtained
  - BCSOR:018 BCSO:0531 | constrained by: how far tolerance transfers is bounded by how much target and signalling the two agents share
  - BCSOR:024 BCSO:0150 | causes: switching agents within a shared mechanism can still end in nonresponse
  - BCSOR:041 BCSO:0579 | requires precondition: prior sustained exposure to the first agent must have occurred
  - BCSOR:025 BCSO:0401 | contributes to: incomplete cross-tolerance is the reason a switch is made at a reduced rather than an equianalgesic dose
---
# BCSO:0331 Cross-tolerance

## 1. Identity
ID BCSO:0331, label Cross-tolerance, module M05 Stress, Adaptation & Compensation, release parent BCSO:0076 Tolerance, tier 2.
Release definition (RC-3.0 draft): "Tolerance to one agent that confers reduced response to another agent acting through a shared target or mechanism."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A state, or more precisely the reduced-responsiveness disposition that the parent Tolerance BCSO:0076 names, individuated by the fact that it is expressed towards an agent other than the one that induced it. It is not a process; the processes that produce it are Target down-regulation BCSO:0339, Desensitization BCSO:0328 and counter-regulatory adaptation. [authoring judgment]

## 3. Scope and distinctions
An instance names the inducing agent, the exposure that induced tolerance, the second agent, the shared target or pathway, and the measured shortfall in response to the second agent at a dose predicted to be equivalent. Canonical instances: tolerance between opioids acting at the mu receptor, between benzodiazepines and alcohol and other positive allosteric modulators of the GABA-A receptor, and between organic nitrates.
- Tolerance BCSO:0076: the parent and the same-agent case.
- Desensitization BCSO:0328: a mechanism, usually rapid and reversible at the receptor; cross-tolerance is about which agents the loss extends to, not about how fast it arose.
- Pharmacodynamic interaction BCSO:0407 (M09): two agents present together modifying each other's effect. Cross-tolerance is sequential and persists after the first agent is gone, which is the separating test.
- Intervention resistance BCSO:0329: a heritable or population-level change in the target; cross-tolerance is adaptation within one system and is reversible after washout.
- Cross-resistance in a pathogen or tumour population is the population-level analogue and belongs with Selection pressure BCSO:0338 and Intervention resistance BCSO:0329, not here.
- Physical dependence BCSO:0335: dependence frequently accompanies tolerance but is a different disposition, revealed by withdrawal rather than by a blunted response.

## 4. Necessary conditions
- Established tolerance to a first agent, demonstrated or inferred from an adequate exposure history.
- A second agent that shares the target or a downstream step: without a shared mechanism a reduced response is coincidence, not cross-tolerance.
- A measured shortfall in the second agent's effect against the dose predicted from a non-tolerant reference (A45 makes the reference explicit).
- Reversibility over a washout, which separates the class from resistance.

## 5. Required attributes
- `inducing_agent_ref`, `exposure_history`, `second_agent_ref`, `shared_target_ref`, `predicted_equivalent_dose` with its conversion basis, `observed_response`, `shortfall_estimate`, `direction` (cross-tolerance is often asymmetric), `population_context` (A45), `time` (A02).

## 6. Connections
- is_a BCSO:0076 Tolerance (release parent).
- mediated by (BCSOR:026) BCSO:0529 Pharmacological target: the shared target is the mechanism by which the loss transfers.
- inhibits (BCSOR:111) BCSO:0147 Expected response: the effect predicted for the substitute agent is not obtained.
- constrained by (BCSOR:018) BCSO:0531 Selectivity: the degree of overlap in target and signalling bounds the transfer; agents sharing a receptor but biased to different pathways may transfer incompletely.
- causes (BCSOR:024) BCSO:0150 Nonresponse: asserted under the mechanistic model in field 8, not as a bare causal claim (A14).
- requires precondition (BCSOR:041) BCSO:0579 Exposure: prior sustained exposure to the inducing agent.
- contributes to (BCSOR:025) BCSO:0401 Dose adjustment: incomplete cross-tolerance is the stated reason for reducing the calculated dose on an opioid switch.
- Incoming: Target down-regulation BCSO:0339 is a mechanism; Cross-tolerance is read by M09 when an alternative agent is chosen after nonresponse.

## 7. Domain profile bindings
Not warranted: no clinical terminology carries cross-tolerance as a codable finding; profiles bind the agents and the exposure history instead, and the relation between them stays in the reasoning layer.

## 8. Physiological exemplar
Opioids: sustained mu-receptor agonism produces tolerance through receptor phosphorylation, arrestin recruitment, internalization and adaptive changes in adenylyl cyclase signalling, and the loss extends to other mu agonists [S1, high] [S2, high]. The transfer is incomplete and asymmetric, which is the clinical basis of opioid rotation: patients tolerant to one agonist often respond to another at a dose well below the calculated equianalgesic dose, and guidance is to reduce the calculated dose, commonly by 25 to 50 per cent, when rotating, with larger reductions for methadone [S3, moderate] [S2, high]. Benzodiazepines, alcohol and barbiturates show cross-tolerance at the GABA-A receptor, which is why benzodiazepines can be substituted for alcohol in withdrawal [S2, high]. In the pressor case, cross-tolerance limits the move from one catecholamine to another: noradrenaline, adrenaline and dopamine all act through adrenergic receptors, so after prolonged exposure switching catecholamines is less promising than adding vasopressin, which acts at V1 receptors [S4, moderate] [authoring judgment].

## 9. Failure and pathophysiology
The characteristic failure is an overdose on switching: the clinician applies an equianalgesic or equipotent table that assumes no cross-tolerance, or assumes complete cross-tolerance, and gets either toxicity or uncontrolled symptoms [S3, moderate]. The mirror failure is declaring treatment failure for a whole mechanism class on one agent's nonresponse when the transfer may be partial and another agent in the class could work at a reduced dose [S2, high].

## 10. Observables and measurement
Measured as the ratio of the dose of the second agent needed for a reference effect in a tolerant system to the dose in a non-tolerant reference. In opioids, the operational observable is the dose actually required after rotation against the dose calculated from conversion tables; the gap is the incomplete cross-tolerance [S3, moderate]. Experimentally, a parallel rightward shift of the second agent's concentration-response curve with E_max preserved indicates a competitive or reserve-sparing picture, while a fall in E_max indicates loss of effective target (A42 governs the endpoint being held constant).

## 11. Temporal behaviour
Follows the time course of the underlying adaptation: days to weeks for opioid analgesic tolerance in sustained therapy, hours for nitrate tolerance, which is why nitrate-free intervals of 10 to 12 hours a day are used [S2, high]. Recovery after withdrawal of the inducing agent takes days to weeks and is the test that distinguishes this class from resistance.

## 12. Clinical reasoning use
Question: if this agent has stopped working, will another agent in the same class work, and at what dose? The error from ignoring the class is a dose conversion that kills, and the error from over-applying it is abandoning an entire drug class after one failure [S3, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Opioid rotation with dose reduction for incomplete cross-tolerance is standard practice recommended in palliative and pain guidance, resting on observational series and pharmacological reasoning rather than randomized comparisons [Evidence: expert consensus] [S3, moderate]. Nitrate-free intervals to prevent and reverse nitrate tolerance are established in angina management [Evidence: guideline] [S2, high]. Benzodiazepine substitution in alcohol withdrawal exploits GABA-A cross-tolerance and reduces seizures and delirium [Evidence: RCT] [S5, moderate]. Adding an agent with a different receptor, as with vasopressin alongside noradrenaline, is the pressor-case counterpart and is suggested when noradrenaline requirements remain high [Evidence: guideline] [S4, moderate].

## 14. Non-biological realization
Robustness gained against one input generalizing to related inputs: a model hardened against one perturbation family becomes less responsive to others in the same family, and a filter tuned out by one spam pattern suppresses neighbouring patterns. The useful transfer and the unwanted transfer come from the same shared representation, which is the point of the class. Mapping kind: analogy; TM0. [authoring judgment]

## 15. Mathematical representation
Let E_i(C) = E_max,i * phi_i * C^n / (EC50_i^n + C^n) be the response to agent i, where phi_i is the residual responsiveness of the shared target to agent i. Cross-tolerance from agent 1 to agent 2 is phi_2 < 1 after an exposure history of agent 1, with the transfer coefficient kappa = (1 - phi_2) / (1 - phi_1) in [0, 1]: kappa = 1 is complete cross-tolerance, kappa = 0 none. The practical dose rule follows: the dose of agent 2 required for a target effect scales as 1/phi_2, so the clinical reduction factor on a conversion table is phi_2 itself, and the asymmetry of the pair (kappa_12 different from kappa_21) is a measurable property, not an anomaly.

## 16. Parameters and ranges
- transfer coefficient of tolerance between two agents | kappa | 0 to 1; 0 none, 1 complete | dimensionless | [authoring judgment]
- recommended reduction of the calculated equianalgesic dose on opioid rotation | f_reduce | about 25 to 50 (larger for methadone) | percent | [S3, moderate]
- nitrate-free interval used to limit nitrate tolerance | T_free | about 10 to 12 | h | [S2, high]
- time to measurable opioid analgesic tolerance in sustained therapy | tau_tol | days to weeks | d | [S2, high]
- residual responsiveness to the second agent | phi_2 | fitted from the dose actually required against the predicted dose | dimensionless | [authoring judgment]

## 17. Computational realization
A `CrossTolerance` assertion `{inducing_agent, exposure_history, second_agent, shared_target, predicted_dose, observed_requirement, kappa_estimate, direction}`. RT05 (semantic validator) refuses an agent switch computed from an equivalence table when an exposure history exists and no cross-tolerance adjustment is recorded; RT07 (reasoning engine) ranks alternative agents by target overlap, so a different-target option is preferred over a same-target one after nonresponse; RT08 presents the reduced starting dose with its basis. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It qualifies P018 MechanismMatched: an intervention matched to the right mechanism can still fail when the target has adapted, so mechanism matching and target responsiveness are separate checks, and it is a trigger condition for P017 ReassessmentRequired after a within-class switch fails. [authoring judgment]

## 19. Executable check
`cross_tolerance(agent1, agent2, history)` returns TRUE, FALSE or UNKNOWN with a transfer estimate. It refuses TRUE when no shared target or pathway is declared, refuses TRUE when the second agent's reference dose comes from a conversion table whose population differs from the patient without that being flagged, and returns UNKNOWN rather than TRUE when the exposure history of the first agent is not documented.

## 20. Falsifier
If a system tolerant to agent 1 responded fully to agent 2 at the non-tolerant reference dose, repeatedly and with the endpoint held constant, there is no cross-tolerance between that pair for that endpoint. If the claimed shared target were pharmacologically eliminated and the transfer persisted, the mechanism named in field 8 is wrong.

## 21. Competency questions
- Will switching within this drug class restore response, and at what dose?
- Which alternative agents share the adapted target, and which do not?
- Is the shortfall after a switch evidence of cross-tolerance, of a wrong conversion factor, or of a worsening condition?

## 22. Axiom bindings
- A07 Compensation distinction: raising the dose of a substitute agent to regain output does not resolve the adaptation that made the switch necessary.
- A20 Nonresponse reassessment: a failed within-class switch is itself a nonresponse and triggers reassessment of mechanism and diagnosis.
- A45 Reference contextuality: the predicted equivalent dose is relative to a declared non-tolerant reference population and conversion basis.

## 23. Source register
- S1: Williams JT, Ingram SL, Henderson G et al., 2013, Regulation of mu-opioid receptors: desensitization, phosphorylation, internalization, and tolerance, Pharmacological Reviews 65(1):223 to 254.
- S2: Brunton LL, Hilal-Dandan R and Knollmann BC (editors), 2017, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; tolerance, cross-tolerance, opioid and nitrate tolerance; edition and page to confirm.
- S3: Fine PG and Portenoy RK for the Ad Hoc Expert Panel on Evidence Review and Guidelines for Opioid Rotation, 2009, Establishing "best practices" for opioid rotation: conclusions of an expert panel, Journal of Pain and Symptom Management 38(3):418 to 425.
- S4: Levy B, Fritz C, Tahon E, Jacquot A, Auchet T and Kimmoun A, 2018, Vasoplegia treatments: the past, the present, and the future, Critical Care 22(1):52, doi:10.1186/s13054-018-1967-3.
- S5: Mayo-Smith MF for the American Society of Addiction Medicine Working Group, 1997, Pharmacological management of alcohol withdrawal: a meta-analysis and evidence-based practice guideline, JAMA 278(2):144 to 151.

## 24. Known gaps and limitations
Release finding: the definition says "shared target or mechanism" without requiring that the shared element be declared, yet without it the class cannot be distinguished from coincidence; the record adds that requirement in field 4 and a reviewer should consider tightening the definition. The class is also asymmetric in practice (tolerance to A reduces response to B more than the reverse) and neither the definition nor the parent carries direction, so the record puts it in the required attributes. Wanted relation: a "transfers to / transferred from" relation between two agents through a shared target; BCSOR:026 mediated by is used here and names the target but not the pair. The quantitative reduction factors in field 16 come from expert guidance built on observational series, not trials, and are graded moderate for that reason.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
