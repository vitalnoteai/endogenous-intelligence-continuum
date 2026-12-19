---
id: BCSO:0792
label: Population-level intervention
module: M26
parent: BCSO:0133
constraints: A14, A16, A37, A50, A52, A53
predicates: none
links:
  - BCSOR:039 BCSO:0777 | the unit of delivery is a population, not an individual member
  - BCSOR:039 BCSO:0005 | many population-level interventions change the shared environment (food supply, roads, water, law)
  - BCSOR:039 BCSO:0784 | a population-level intervention targets a determinant across the whole distribution
  - BCSOR:039 BCSO:0787 | the intended effect is a change in incidence (or distribution) in the population
  - BCSOR:059 BCSO:0179 | governed by: population-level interventions are enacted through policy, regulation or programme rules
  - BCSOR:094 BCSO:0276 | its effect is asserted at population scale and the individual benefit may be small or unobservable
---
# BCSO:0792 Population-level intervention

## 1. Identity
ID BCSO:0792, label Population-level intervention, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0133 Intervention. Tier 2.
Definition (RC-3.0 additions): "An intervention whose unit of delivery is a population or its environment rather than an individual member."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A deliberate process whose recipient is a population or its shared environment. Parent Intervention fits. It is Rose's population strategy: shifting the whole distribution of a determinant rather than selecting high-risk individuals [S1, high] [S2, high].

## 3. Scope and distinctions
An instance names the population, the environment or determinant changed, the instrument (law, regulation, fortification, design), the expected change in incidence or distribution, and the evaluation. Examples: mandatory folic acid fortification of grain; speed limits and seat belt laws; regionalized trauma systems; salt reduction in processed foods.
- Intervention BCSO:0133 (parent): any deliberate action. Test: the unit of delivery here is the population; no member is individually selected.
- Preventive intervention BCSO:0134: aims at future dysfunction. Test: a population-level intervention may be preventive or not (a trauma system improves care after injury); a preventive intervention may be individual.
- Accommodation BCSO:0780: changes context for an individual with an impairment. Test: a population-level intervention changes the context for all (universal design, accessibility law).
- Structural intervention BCSO:0425: changes a system's structure or topology. Test: population-level is about the unit of delivery, structural about the mode of action; a trauma system is both.
- Screening BCSO:0797: applied to members of a population one by one. Test: screening selects individuals; a population-level intervention does not.

## 4. Necessary conditions
- A defined population or shared environment as recipient.
- No individual selection for delivery.
- A declared target (determinant, environment, incidence) and expected population-scale effect. Remove the population unit of delivery and it is an individual intervention applied many times.

## 5. Required attributes
- `population_ref`, `environment_or_determinant_ref`, `instrument` (law, regulation, product standard, service design), `authority_ref`, `expected_effect` (on incidence or distribution), `evaluation_design` (interrupted time series, natural experiment), `equity_impact`, `start`, `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0133 Intervention (RC-3.0 parent).
- targets (BCSOR:039) BCSO:0777 Population: women of reproductive age, through the whole food supply.
- targets (BCSOR:039) BCSO:0005 Environment: enriched grain products.
- targets (BCSOR:039) BCSO:0784 Determinant: low folate intake.
- targets (BCSOR:039) BCSO:0787 Incidence: neural tube defect birth prevalence as the measured proxy.
- governed by (BCSOR:059) BCSO:0179 Policy: a national food standard.
- valid at scale (BCSOR:094) BCSO:0276 Scale: population.

## 7. Domain profile bindings
Not warranted: population-level interventions are policies, regulations and programmes with no clinical terminology code; they bind through the legal or programme instrument that enacts them.

## 8. Physiological exemplar
US mandatory fortification of enriched cereal grain products with folic acid, at 140 micrograms per 100 g, took full effect in 1998 [S3, moderate]; neural tube defect birth prevalence fell by about 19 percent from before to after fortification [S4, moderate]. In the haemorrhage exemplar, a regionalized trauma system is a population-level change in the care environment; care at trauma centres was associated with lower mortality for severely injured patients [S5, moderate]. [authoring judgment]

## 9. Failure and pathophysiology
Failure modes: no effect because the determinant was not causal at population scale; small individual benefit with harms to some members (Rose's prevention paradox) [S2, high]; widening of outcome disparities when uptake differs between groups (intervention-generated inequalities) [S6, moderate]; and evaluation confounded by secular trends. [authoring judgment]

## 10. Observables and measurement
Population incidence or distribution of the target before and after, in comparison populations; interrupted time series and natural experiments; coverage or exposure to the intervention; disparity measures by subpopulation [S1, high]. [authoring judgment]

## 11. Temporal behaviour
Effects on incidence appear after the latency of the determinant-outcome path (months for fortification and birth defects, years for diet and cardiovascular disease) and persist while the intervention is maintained. [authoring judgment]

## 12. Clinical reasoning use
Question: would changing the population's environment prevent more cases than treating high-risk individuals? Ignoring the class limits prevention to individual consultations, where most cases (arising among the many at moderate risk) are missed [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Folic acid fortification was followed by a fall in neural tube defect birth prevalence in the United States [Evidence: observational] [S4, moderate]. Rose's argument for population strategies rests on the distribution of risk in populations [Evidence: expert consensus] [S2, high]. Trauma-centre care and lower mortality come from an observational national evaluation [Evidence: observational] [S5, moderate].

## 14. Non-biological realization
A fleet-wide configuration change, policy update or environment change (a new default safety filter, a library upgrade for all instances), delivered to the population of deployed agents rather than to selected instances. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Let the distribution of determinant X in population Π be F_X. A population-level intervention maps F_X to F'_X (for example a shift by δ), so incidence changes from I = ∫ r(x) dF_X(x) to I' = ∫ r(x) dF'_X(x), with r(x) the risk at level x. Cases prevented = N (I − I'). Individual benefit r(x) − r(x − δ) may be small while N (I − I') is large [S2, high].

## 16. Parameters and ranges
- US folic acid fortification level for enriched cereal grain products | c_FA_US | 140 | micrograms per 100 g | [S3, moderate]
- decline in US neural tube defect birth prevalence after fortification | dP_NTD | about 19 | percent | [S4, moderate]

## 17. Computational realization
A `PopulationLevelIntervention` record with population, environment or determinant target, instrument and evaluation. RT09 (assurance kernel) checks authority for actions applied to a whole population; RT11 (monitor) tracks population incidence and disparities before and after; RT05 (semantic validator) refuses claiming an individual-level effect from a population-level evaluation. [authoring judgment]

## 18. Predicate roles
No predicate names Population-level intervention. As an intervention it is evaluated by P007 ActionAdmissible (authority at population scale), and P018 MechanismMatched requires that its target determinant be linked to the outcome by a declared causal or policy relation, not only a correlation [S7, high]. [authoring judgment]

## 19. Executable check
`validate_population_level_intervention(x)` refuses one with no defined population or environment, refuses one that selects individual members for delivery (that is screening or individual prevention), refuses one with no authority reference, and refuses an expected effect stated only at individual scale.

## 20. Falsifier
If population-level interventions acting on causal determinants consistently produced no change in population incidence relative to comparison populations, the population strategy this class encodes would be wrong.

## 21. Competency questions
- Which determinant does this intervention change, in which population, by what instrument?
- What change in incidence is expected, and how will it be evaluated?
- Could it widen disparities between subpopulations?

## 22. Axiom bindings
- A14 Causal-claim burden: the expected effect is a causal claim at population scale.
- A16 Intervention rationale: the target determinant is named.
- A37 Multi-scale consistency: population benefit is not read as individual benefit.
- A50 Transportability burden: an effect in one country or period is moved to another only with declared assumptions.
- A52 Value plurality: population interventions affect members with different preferences.
- A53 Scale binding: population scale.

## 23. Source register
- S1: Rose G, 1985, Sick individuals and sick populations, International Journal of Epidemiology 14(1):32 to 38.
- S2: Rose G, 1992, The Strategy of Preventive Medicine, Oxford University Press (page to confirm).
- S3: US Food and Drug Administration, 1996, Food standards: amendment of standards of identity for enriched grain products to require addition of folic acid, Federal Register 61(44):8781 (page range to confirm).
- S4: Honein MA, Paulozzi LJ, Mathews TJ, Erickson JD and Wong LY, 2001, Impact of folic acid fortification of the US food supply on the occurrence of neural tube defects, JAMA 285(23):2981 to 2986.
- S5: MacKenzie EJ et al., 2006, A national evaluation of the effect of trauma-center care on mortality, New England Journal of Medicine 354(4):366 to 378.
- S6: Lorenc T, Petticrew M, Welch V and Tugwell P, 2013, What types of interventions generate inequalities? Evidence from systematic reviews, Journal of Epidemiology and Community Health 67(2):190 to 193.
- S7: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P018.

## 24. Known gaps and limitations
The class is defined by unit of delivery, which cuts across preventive, structural and supportive interventions; several subclasses will be multiply classified. No relation records the risk of widening disparities; BCSOR:048 has adverse effect targets responses, and Outcome disparity BCSO:0788 is an assessment, so the link was not made; wished relation "may widen" or an adverse-effect reading for distributional harms. BCSOR:126 counteracts does not fit, because the target is a determinant, not a maintained mechanism. The 19 percent figure and fortification level are cited from memory of the sources; confirm.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
