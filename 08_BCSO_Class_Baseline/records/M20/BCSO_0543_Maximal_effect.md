---
id: BCSO:0543
label: Maximal effect
module: M20
parent: Information content entity
constraints: A01, A12, A34, A43, A45
predicates: none
links:
  - BCSOR:101 BCSO:0520 | derived from: E_max is the fitted upper asymptote of a concentration-response relationship
  - BCSOR:102 BCSO:0521 | indicator of: the attainable maximum stands in for efficacy as realised in a given system
  - BCSOR:018 BCSO:0557 | constrained by: receptor reserve decides how much target loss the maximum tolerates before it falls
  - BCSOR:018 BCSO:0048 | constrained by: the system's own capacity bounds the response, so no agent's maximum can exceed what the effector can do
  - BCSOR:079 BCSO:0242 | E_max has a unit of measure, which is the unit of the declared response measure
  - BCSOR:033 BCSO:0530 | the maximum conflicts with potency as a basis for ranking agents, since the two order agents differently
---
# BCSO:0543 Maximal effect

## 1. Identity
ID BCSO:0543, label Maximal effect, module M20 Pharmacodynamics & Modulation, frozen parent Information content entity.
Frozen definition: "The largest response an agent can produce in a given system, the upper asymptote of its concentration-response curve (Emax)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
An information content entity: a fitted value with a unit, a system of reference and an uncertainty. The frozen parent fits. The definition binds the value to a system twice over, in "in a given system" and in "its concentration-response curve", which is correct and is what keeps E_max from being read as a property of the drug. [authoring judgment]

## 3. Scope and distinctions
An instance is one fitted asymptote: the maximal rise in systemic vascular resistance obtainable with noradrenaline in a named preparation, the maximal analgesic effect of a partial agonist on a named scale.
- Potency BCSO:0530 and Half-maximal effective concentration BCSO:0539: where on the concentration axis, not how high. The standing clinical error is to read "more potent" as "stronger"; this class is the quantity that "stronger" should mean [S1, high].
- Efficacy BCSO:0521: the disposition. E_max is the system-filtered observable of it, so two agents of different efficacy can share an E_max in a high-reserve tissue and separate in a low-reserve one, which is why the frozen definition's "in a given system" cannot be dropped [S2, high].
- Capacity BCSO:0048 and Reserve capacity BCSO:0050: the system's own ceiling, which bounds every agent's maximum; a vasopressor cannot raise pressure beyond what the vasculature and the heart can generate.
- Partial agonist BCSO:0528: defined by an E_max below the system maximum at full occupancy.
- Receptor reserve (BCSO:0557, Tier 2): the reason an E_max is robust to partial target loss until the reserve is gone.
- A clinically imposed ceiling, such as a maximum licensed dose, is not an instance: it limits the exposure, not the attainable response, and conflating the two is a distinct error.

## 4. Necessary conditions
- A curve with a demonstrated plateau. Remove it and the asymptote is an extrapolation, not a measured maximum (A12) [S3, high].
- A declared response measure with a unit, since the value is in response units and comparisons across measures are meaningless (A43).
- A declared system, because the value is system-filtered by reserve, coupling and effector capacity (A45).
- Exposure sufficient to reach the plateau, as against a dose ceiling that stopped short of it.

## 5. Required attributes
- `agent_ref`, `response_measure`, `unit`, `system_ref`, `value`, `confidence_interval`, `E_0` of the same fit, `EC50` of the same fit, `nH`, `curve_ref` (BCSO:0520), `plateau_demonstrated` (boolean), `system_maximum` where known, `conditions`, `time` of determination (A02).

## 6. Connections
- is_a Information content entity (upper level, not one of the 300).
- derived from (BCSOR:101) BCSO:0520 Concentration-response relationship: the value is a fitted parameter of that curve and inherits its provenance and uncertainty; quoting it apart from the fit loses both.
- indicator of (BCSOR:102) BCSO:0521 Efficacy: the attainable maximum is how efficacy appears once the system's amplification and ceiling have acted on it, which makes E_max an indicator rather than a measure of the disposition.
- constrained by (BCSOR:018) BCSO:0557 Receptor reserve: with large reserve the maximum survives substantial loss of functional targets, which is why irreversible blockade shifts curves before it lowers ceilings.
- constrained by (BCSOR:018) BCSO:0048 Capacity: the effector's own maximum bounds every agent's maximum, so a ceiling can belong to the system rather than to the drug, and distinguishing the two is the central diagnostic question for this class.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: the value carries the unit of the declared response measure, so two E_max values are comparable only on one measure.
- conflicts with (BCSOR:033) BCSO:0530 Potency: the two parameters order agents differently, and a ranking that uses one as if it were the other inverts clinical advice; the conflict is recorded so a runtime cannot treat them as one axis.
- Incoming: Partial agonist BCSO:0528 is defined against it; Non-competitive and irreversible antagonism lower it; Half-maximal effective concentration BCSO:0539 is defined as half of it.

## 7. Domain profile bindings
Not warranted: no terminology in a named domain profile carries a fitted response asymptote with its measure, unit and system, so a code would identify the substance and lose the quantity. [authoring judgment]

## 8. Physiological exemplar
Vasopressor use in septic shock. Noradrenaline is titrated to a mean arterial pressure target of 65 mmHg, and when pressure is not achieved the guideline advises adding vasopressin rather than escalating noradrenaline without limit, which is an E_max argument made clinically: beyond some point the curve is flat and further dose adds adrenergic adverse effects without pressure [S4, high]. The ceiling in a shocked patient is often the system's and not the drug's: with a depleted intravascular volume and an acidotic, hypoperfused myocardium, the attainable pressure is bounded by preload and contractility, so the agent's own asymptote is never the operative limit [S1, high] [S5, high]. The haemorrhage arm makes the same point more sharply, since in uncontrolled bleeding no vasopressor's maximum substitutes for the lost volume, and guidelines accordingly subordinate vasopressors to haemorrhage control and transfusion [S5, high].

## 9. Failure and pathophysiology
E_max falls for identifiable reasons, and distinguishing them is the clinical work. Loss of functional targets beyond the reserve lowers it, as irreversible blockade does in its second phase [S6, high]. Desensitization and receptor down-regulation lower it over hours to days, which at the bedside appears as a ceiling that was not there yesterday [S1, high]. Effector failure lowers it without any receptor change: a myocardium that cannot contract harder caps an inotrope whatever its receptor pharmacology [S1, high]. Measurement fails when the plateau was never reached, which yields an asymptote fitted from the rising limb and can be wrong by a large factor, and when a dose ceiling is reported as a response ceiling [S3, high] [authoring judgment].

## 10. Observables and measurement
Observable: the upper asymptote of the response, in the units of the declared response measure. Procedure: concentrations spanning and exceeding the plateau, fitted by nonlinear regression together with E_0, EC50 and nH, with the plateau demonstrated rather than assumed; for a partial agonist, E_max is additionally expressed as a fraction of a named full agonist's maximum in the same system [S3, high] [S7, high]. Units: those of the response measure, such as mmHg, or dimensionless as a fraction of the system maximum. Limits: the value is only as good as the top of the curve, and an E_max without a confidence interval or without evidence of a plateau should not be used for an agent choice (A12) [S3, high].

## 11. Temporal behaviour
The value is a steady-state quantity, so each point of the curve needs equilibration and a maximum read during fast titration is biased [S1, high]. Over hours to days it drifts downward with desensitization, down-regulation and effector fatigue, so a ceiling recorded at admission should not be assumed at 24 hours in a patient on a continuous infusion [S1, high]. In acute decompensation the system's own capacity can fall within minutes, which moves the operative ceiling faster than any pharmacodynamic change could [S5, high].

## 12. Clinical reasoning use
Question: is the ceiling we have hit the agent's or the system's, and would another agent raise it? This is the question that decides between escalating, adding a second mechanism, and treating the system limitation instead; the three answers are not interchangeable, and only the third helps when the limit is preload [S4, high] [S5, high]. The error from ignoring the class is escalation into a flat part of the curve, which buys adverse effects and no response, and its mirror, abandoning an agent whose ceiling was adequate but whose potency merely required a higher dose [S1, high].

## 13. Intervention and pharmacological evidence
Guidelines in septic shock recommend adding vasopressin when noradrenaline requirements rise rather than escalating a single agent indefinitely, which is the clinical operationalisation of a response ceiling and a second mechanism [Evidence: guideline] [S4, high]. The randomised comparison of a higher with a lower mean arterial pressure target found no overall mortality difference and more atrial fibrillation with the higher target, which is evidence that pushing further up the curve is not free [Evidence: RCT] [S8, moderate]. European trauma guidance subordinates vasopressor use to bleeding control and volume replacement, which is the statement that the ceiling in haemorrhage is the system's [Evidence: guideline] [S5, high]. The operational model gives the mechanistic account of how the observed maximum relates to efficacy and reserve [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
The ceiling of behaviour change an intervention can produce in a given model: the largest shift a steering vector achieves at any magnitude before it degrades the model, or the maximum throughput a tuning parameter can reach before another stage binds. The transferable discipline is the diagnosis, since a flat response can mean the intervention is saturated or the system is, and the remedies differ. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
From the Hill form E = E_0 + (E_max - E_0)·C^nH/(EC50^nH + C^nH), E_max is the limit of E as C tends to infinity. In the operational model the observed maximum is E_max,obs = E_sys·tau/(1 + tau), where E_sys is the system's own maximum, so a full agonist with tau >> 1 approaches E_sys and a partial agonist falls short of it in proportion to tau; with a fraction q of functional targets remaining, tau is replaced by q·tau, which is why the maximum is preserved while q·tau >> 1 and falls thereafter. Intrinsic activity is the ratio alpha = E_max,obs(agent)/E_max,obs(reference full agonist) in the same system, and is dimensionless [S2, high] [S7, high] [S6, high].

## 16. Parameters and ranges
- maximal effect, the fitted upper asymptote | E_max | agent- and system-specific; mandatory with the response measure and unit | response units of the declared measure | [S7, high]
- baseline response of the same fit, from which the maximum is measured | E_0 | measured, not assumed zero | response units of the declared measure | [S7, high]
- intrinsic activity relative to a named full agonist in the same system | alpha | 0 to 1 for agonists; below 1 defines a partial agonist | dimensionless | [S7, high]
- operational efficacy determining how close the observed maximum comes to the system maximum | tau | E_max,obs = E_sys·tau/(1 + tau) | dimensionless | [S2, high]
- half-maximal effective concentration of the same fit, which this value is the reference for | EC50 | agent- and system-specific | mol/L | [S7, high]
- fraction of functional targets remaining, below which the maximum itself falls | q | maximum preserved while q·tau >> 1 | dimensionless | [S6, high]
- mean arterial pressure target in septic shock, a point on the curve rather than its asymptote | MAP_target | 65 | mmHg | [S4, high]
- noradrenaline infusion rate range over which the bedside ceiling is sought (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | D_NA | 0.01 to 1 | microgram/kg/min | [authoring judgment]

## 17. Computational realization
An `Emax` value object `{agent_ref, response_measure, unit, system_ref, value, ci, E_0, EC50, nH, curve_ref, plateau_demonstrated, system_maximum, conditions, time}`, stored as a child of the curve. RT04 (type and unit checker) enforces response units and refuses to compare an E_max across different response measures or to compare it with a potency (A43); RT05 (semantic validator) refuses a value whose source curve has no demonstrated plateau, refuses a dose ceiling recorded as a response ceiling, and refuses to attribute a flat response to the agent when the declared system maximum is at or below the observed value; RT07 (plan composer) stops escalation when the marginal response per dose increment falls below a declared threshold and proposes a second mechanism instead; RT11 (monitor) refits the asymptote from accumulating titration data and reports a falling ceiling as desensitization or effector failure, which are distinguished by whether other agents at the same effector are also capped. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The value bounds P017 ReassessmentRequired, since a plateau at adequate exposure is nonresponse of a different kind from inadequate exposure and must be routed to a mechanism change; it informs P005 ReserveAdequate, because a ceiling set by the effector rather than by the agent is a statement about capacity; and it is an input to P007 ActionAdmissible, because escalation into a flat region is an action whose hazard is not matched by any expected benefit [S9, high].

## 19. Executable check
`emax_valid(record)` and `marginal_response(record, dose_step)` operate on the value with its curve. The validator refuses a value with no response measure or unit; refuses one whose curve has no demonstrated plateau; refuses a point estimate with no interval where an agent choice depends on it; refuses to compare values across response measures or systems; and refuses to record a maximum licensed dose as a maximal effect. `marginal_response` refuses to return a benefit estimate for a dose step whose predicted response increment is below the declared resolution of the response measure.

## 20. Falsifier
If, in the declared system, a higher concentration produced a materially larger response than the recorded asymptote while the curve was otherwise as described, the value is wrong for that system. At class level: if an agent's response rose without bound as concentration rose, in a system whose effector capacity was not itself the limit, the notion of an upper asymptote would not apply to that agent.

## 21. Competency questions
- Is this ceiling the agent's or the system's, and what observation distinguishes them?
- Did the curve this value came from reach a plateau, and over what exposure range?
- Has the attainable maximum fallen since it was last measured, and is that desensitization or effector failure?

## 22. Axiom bindings
- A01 Contextualized identity: the value carries the system, response measure and conditions it was obtained in.
- A12 Uncertainty explicitness: an asymptote fitted without a plateau is an extrapolation and must say so.
- A34 Semantic determinacy: response measure, unit and value domain are declared so validation is deterministic.
- A43 Unit compatibility: maxima on different response measures are not comparable without declared conversion.
- A45 Reference contextuality: the preparation, reference full agonist and conditions are part of the value.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, dose-response, partial agonism and adrenergic agents (chapter and page to confirm); not verified online in this pass.
- S2: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S3: Goutelle S et al., 2008, The Hill equation: a review of its capabilities in pharmacological modelling, Fundamental and Clinical Pharmacology 22(6):633 to 648; page range not independently verified.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S6: Furchgott RF, 1966, The use of beta-haloalkylamines in the differentiation of receptors and in the determination of dissociation constants of receptor-agonist complexes, Advances in Drug Research 3:21 to 55; page range not independently verified.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: Asfar P et al., 2014, High versus low blood-pressure target in patients with septic shock, New England Journal of Medicine 370(17):1583 to 1593.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P005, P007 and P017.

## 24. Known gaps and limitations
Release finding: the definition identifies the largest response an agent can produce with the upper asymptote of its curve, which conflates two things that come apart in practice: the agent's own ceiling and the system's effector capacity. In a shocked patient the operative ceiling is usually the system's, and the record has to carry `system_maximum` as a separate attribute to say so; a later release should either define the class as the agent's attainable maximum in a stated system, with the system maximum as a sibling class, or add an explicit system-ceiling class. Second finding: nothing in the definition requires the plateau to have been demonstrated, which is what makes an asymptote a measurement rather than an extrapolation. Third finding: Maximal effect sits under Information content entity while Efficacy BCSO:0521 sits under Disposition and Potency BCSO:0530 under Quality, which is the right three-way split, but the module has no stated rule for which of the three a given reported number belongs to, so an imported "Emax" field could be filed under any of them. Wanted links: BCSOR:101 BCSO:0539 Half-maximal effective concentration, Tier 2, since the two are parameters of one fit and that value is defined against this one; BCSOR:111 BCSO:0546 Non-competitive antagonism, Tier 2, which lowers this value and is better asserted from that record. Relation wanted: a "bounded by system ceiling" relation distinct from BCSOR:018 constrained by, so that an agent-level and a system-level limit can be told apart by a runtime without reading the note text.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
