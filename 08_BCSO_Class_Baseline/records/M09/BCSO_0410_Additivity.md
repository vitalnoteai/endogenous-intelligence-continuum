---
id: BCSO:0410
label: Additivity
module: M09
parent: BCSO:0146
constraints: A12, A14, A39
predicates: none
links:
  - BCSOR:106 BCSO:0414 | additivity is the case in which the observed joint effect satisfies the prediction of the declared combination reference model within its uncertainty
  - BCSOR:032 BCSO:0104 | an additivity call carries the uncertainty of the observed and predicted joint effects; equality is always equality within an interval
  - BCSOR:094 BCSO:0276 | additivity holds for one endpoint at one scale (receptor, organ, patient, population) and is not projected to another
---
# BCSO:0410 Additivity

## 1. Identity
ID BCSO:0410, label Additivity, module M09 Intervention & Treatment Logic, release parent BCSO:0146 Interaction.
Release definition (RC-3.0 draft, Tier 2): "A combination effect equal to that predicted by a declared reference model."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational quality of a combination, read as an outcome classification: the joint effect of two or more agents or interventions stands in the "equal to the reference" relation. Parent Interaction fits only loosely, because additivity is the null case in which the agents do not interact beyond what the reference model already assumes (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the agents and their doses, the endpoint, the reference model, the observed joint effect, the predicted joint effect and the tolerance within which they were judged equal. The textbook instance is the sham combination: a drug combined with itself (or with a dilution of itself) is Loewe-additive by construction, which is why Loewe additivity is the usual reference for agents sharing a mechanism [S2, high] [S3, high].
- Synergy BCSO:0427: joint effect greater than the reference. Test: observed minus predicted exceeds the tolerance in the beneficial direction.
- Sub-additivity BCSO:0426: joint effect smaller than the reference. Test: observed falls short of predicted beyond the tolerance.
- Combination reference model BCSO:0414: the null model itself; additivity is the finding that the null holds for a given combination and endpoint.
- Pharmacodynamic interaction BCSO:0407: the relation between agents acting at effect level; additivity is one of its possible directions, and under the Bliss reference "additive" and "independent" mean the same thing [S4, high].
- Arithmetic sum of effects: not the definition. Simple effect summation is not a valid reference for curved concentration-response relationships, because a drug added to itself would then appear synergistic or antagonistic depending on curve shape [S2, high].

## 4. Necessary conditions
- A declared reference model (Loewe, Bliss or another named null).
- Single-agent concentration- or dose-response data for each agent on the same endpoint, from which the reference prediction is computed.
- An observed joint effect on that endpoint.
- Agreement of observed and predicted within a declared tolerance or confidence interval. Without a stated tolerance "additive" only means "no interaction detected".

## 5. Required attributes
- `agents[]` with doses or concentrations, `endpoint` with unit and scale, `reference_model_ref`, `predicted_effect` with uncertainty, `observed_effect` with uncertainty, `tolerance` or test used, `combination_index` or `interaction_index` value, `scale` (A53), `population_or_system`, `time_index` (A02).

## 6. Connections
- is_a Interaction BCSO:0146 (release parent, M09).
- satisfies (BCSOR:106) BCSO:0414 Combination reference model: the observed joint effect meets the reference prediction; the reference model plays the role of the criterion.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: an additivity call is a statement of agreement within an interval, not exact equality.
- valid at scale (BCSOR:094) BCSO:0276 Scale: additivity at the receptor does not imply additivity of mortality.
- Incoming: Synergy BCSO:0427 and Sub-additivity BCSO:0426 are defined as departures from the same reference in each direction.

## 7. Domain profile bindings
Not warranted: additivity is an analytic classification of combination data, and no clinical terminology codes it as a concept distinct from drug-pair interaction entries.

## 8. Physiological exemplar
In the shared shock case, noradrenaline and vasopressin raise vascular tone through different receptors (alpha-1 adrenoceptor and V1 receptor), so the natural reference for their joint pressor effect is Bliss independence rather than Loewe [S4, high] [authoring judgment]. The Surviving Sepsis Campaign recommends adding vasopressin rather than escalating noradrenaline beyond about 0.25 to 0.5 micrograms/kg/min [S5, high]; it gives no claim that the combination is additive, synergistic or sub-additive on MAP, and this record makes none. A cleaner pharmacological instance is two full agonists at the same receptor, where Loewe additivity is expected because each behaves as a dilution of the other [S2, high].

## 9. Failure and pathophysiology
Reasoning about additivity fails in four ways: calling a combination synergistic because its effect exceeds the larger single effect (the "highest single agent" fallacy, which is not a valid null) [S2, high]; summing effects on a curved scale [S2, high]; mixing references, so the same data are additive under Bliss and synergistic under Loewe [S3, high]; and treating "no significant departure" in an underpowered study as proven additivity (A12) [authoring judgment].

## 10. Observables and measurement
Observables: single-agent and combination effects on one endpoint at stated doses, with replicate variance. Procedures: isobologram at a fixed effect level (Loewe), effect-based comparison with the Bliss product, or a full response-surface fit with an interaction parameter whose confidence interval spans zero [S3, high] [S6, moderate]. Limits: precision depends on the steepness of single-agent curves and on how many combination points are measured.

## 11. Temporal behaviour
An additivity finding is indexed to the time at which effect was measured. When one agent's effect lags (effect compartment, indirect response), a combination can look sub-additive early and additive at steady state, so time-matched comparison is required [authoring judgment].

## 12. Clinical reasoning use
Question: is this combination doing what two non-interacting agents would do, so that no dose reduction for synergy and no warning for antagonism is warranted? Ignoring the class lets "the combination worked better than either alone" pass as evidence of synergy, which justifies combination regimens and dose cuts on no evidence [authoring judgment].

## 13. Intervention and pharmacological evidence
Additivity under Loewe is the expected result for agents acting through the same mechanism, and under Bliss for agents acting independently; departures need a declared reference to be interpretable [Evidence: mechanistic] [S2, high] [S3, high]. Vasopressin added to noradrenaline in septic shock did not change 28-day mortality compared with noradrenaline alone in VASST; that is an outcome finding, not a test of additivity on MAP [Evidence: RCT] [S7, high].

## 14. Non-biological realization
Two independent model ensembles or two independent fault detectors: if each misses a fault with probability p_A and p_B and they fail independently, the combined detection rate 1 − p_A·p_B is the Bliss reference, and a measured combination that matches it is additive (no shared blind spots, no cooperation). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Loewe additivity at effect level x: d_A/D_A(x) + d_B/D_B(x) = 1, where d_i are the doses in the combination and D_i(x) the single-agent doses giving x; the combination index CI = d_A/D_A(x) + d_B/D_B(x) equals 1 under additivity [S2, high] [S8, moderate]. Bliss independence for fractional effects 0 to 1: E_AB = E_A + E_B − E_A·E_B. Additivity is the claim |E_AB,obs − E_AB,ref| ≤ δ, or equivalently a combination-index or interaction-parameter confidence interval that contains the null value [S3, high].

## 16. Parameters and ranges
- Loewe combination index under additivity | CI | 1 | dimensionless | [S8, moderate]
- Bliss predicted joint fractional effect | E_AB_ref | E_A + E_B − E_A·E_B | dimensionless | [S4, high]
- additivity tolerance on the joint effect | delta_add | study-specific | endpoint unit | [authoring judgment]

## 17. Computational realization
An `AdditivityFinding` attached to a combination record, holding the reference model ref, predicted and observed effects with intervals, and the test used. RT05 (semantic validator) refuses the label without a reference model and a tolerance; RT04 (type and unit checker) refuses comparison of effects on different scales or units (A43); RT08 (planner) uses it to keep combination doses at their single-agent values rather than reducing for synergy. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names additivity; a combination finding only enters P007 ActionAdmissible indirectly, through the dose and safety terms of the regimen it informs.

## 19. Executable check
`classify_combination(obs, ref, tol)` returns additive only when |obs − ref| ≤ tol. It refuses to classify when no reference model is declared, when single-agent curves for either agent on the same endpoint are missing, when obs and ref are on different scales, and when the reference is "highest single agent" or simple effect summation on a nonlinear scale.

## 20. Falsifier
If a sham combination (a drug combined with a dilution of itself) were systematically classified as non-additive under the record's Loewe procedure, the procedure, not the drug, would be shown wrong.

## 21. Competency questions
- Under which reference model was this combination judged, and was the joint effect within tolerance of the prediction?
- Does an additivity finding at the receptor or organ level license a claim at the patient-outcome level?
- Does a "no departure" finding have the precision to exclude clinically relevant synergy or antagonism?

## 22. Axiom bindings
- A12 Uncertainty explicitness: "additive" is agreement within an interval, and lack of power is not proof of additivity.
- A14 Causal-claim burden: the claim that two agents do not interact names the model under which that is judged.
- A39 Model-error allowance: departures from the reference may reflect reference inadequacy (wrong null), not interaction.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0410.
- S2: Berenbaum MC, 1989, What is synergy?, Pharmacological Reviews 41(2):93 to 141.
- S3: Greco WR, Bravo G and Parsons JC, 1995, The search for synergy: a critical review from a response surface perspective, Pharmacological Reviews 47(2):331 to 385.
- S4: Bliss CI, 1939, The toxicity of poisons applied jointly, Annals of Applied Biology 26(3):585 to 615.
- S5: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: Tallarida RJ, 2001, Drug synergism: its detection and applications, Journal of Pharmacology and Experimental Therapeutics 298(3):865 to 872.
- S7: Russell JA, Walley KR, Singer J et al., 2008, Vasopressin versus norepinephrine infusion in patients with septic shock, New England Journal of Medicine 358(9):877 to 887.
- S8: Chou TC and Talalay P, 1984, Quantitative analysis of dose-effect relationships: the combined effects of multiple drugs or enzyme inhibitors, Advances in Enzyme Regulation 22:27 to 55.

## 24. Known gaps and limitations
Release finding: parent Interaction BCSO:0146 is awkward for additivity, which is the absence of interaction beyond the reference; a parent such as "Combination outcome classification" (a quality or assessment of a combination) would hold Additivity, Synergy and Sub-additivity without asserting that every additive pair interacts. The why_needed draft [S1, high] (the null against which synergy and sub-additivity are defined) is right, but it is the reference model BCSO:0414 that is the null; additivity is the finding that the null holds. BCSOR:106 satisfies is used for "meets the reference prediction"; a relation "judged against / reference for" would be cleaner (BCSOR:113 defined against has that label but a resource domain). Index direction: BCSO:0407 field 15 uses an effect ratio I = E_AB/E_ref with I > 1 synergy, while the Loewe combination index used here has CI < 1 synergy; the symbols differ on purpose and a case test must not equate them. Whether noradrenaline plus vasopressin is additive on MAP is not established in the sources cited.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
