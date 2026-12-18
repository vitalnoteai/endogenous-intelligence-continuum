---
id: BCSO:0809
label: Primordial prevention
module: M26
parent: BCSO:0134
constraints: A14, A38, A53, A56
predicates: none
links:
  - BCSOR:039 BCSO:0810 | targets: the policy, governance and resource distribution that create hazardous conditions
  - BCSOR:111 BCSO:0084 | inhibits: it prevents predisposing factors from arising in the population at all
  - BCSOR:013 BCSO:0792 | acts through: delivery is at population or environment level (legislation, taxation, planning)
  - BCSOR:044 BCSO:0793 | precedes: primordial prevention acts before primary prevention, which lowers an existing risk factor
  - BCSOR:111 BCSO:0788 | inhibits: acting on the conditions that generate risk is the lever with the clearest equity rationale
  - BCSOR:102 BCSO:0787 | indicator of: its effect appears as lower incidence years later, with no individual-level signal in between
---
# BCSO:0809 Primordial prevention

## 1. Identity
ID BCSO:0809, label Primordial prevention, module M26 Population, Prevention & Functioning, parent BCSO:0134 Preventive intervention (RC-3.0 draft addition, Tier 3).
Definition: "A preventive intervention that prevents the emergence of risk factors or hazardous conditions in a population."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process: a deliberate action, usually a policy or structural change. Parent Preventive intervention BCSO:0134 fits, as the most upstream of the prevention levels. [authoring judgment]

## 3. Scope and distinctions
Instances: smoke-free legislation and tobacco taxation so that smoking never starts in a cohort; urban design that makes active travel the default; elimination of industrial trans fats from the food supply; secure-by-design and data governance choices that stop vulnerability classes from being created.
- Primary prevention BCSO:0793: lowers exposure or susceptibility where the risk factor already exists in the population. Test: did the risk factor exist in this population before the intervention?
- Health promotion BCSO:0807: builds control and reserve without naming a condition or risk factor.
- Population-level intervention BCSO:0792: names the unit of delivery; primordial prevention is usually delivered that way but is defined by its aim.
- Structural intervention BCSO:0425: changes system structure or topology; a mechanism available to this class, at a different level of description.

## 4. Necessary conditions
- A risk factor or hazardous condition that does not yet exist, or exists minimally, in the target population.
- An action intended to prevent its emergence, not to reduce it once present.
- A population or environment as the unit of effect (A53).

## 5. Required attributes
- `risk_factor_prevented`, `population_ref`, `instrument` (law, tax, standard, design), `baseline_prevalence_of_risk_factor`, `horizon` (often decades), `counterfactual_assumption` (A14), `distributional_effect`.

## 6. Connections
- is_a BCSO:0134 Preventive intervention (release parent).
- targets (BCSOR:039) BCSO:0810 Structural determinant.
- inhibits (BCSOR:111) BCSO:0084 Predisposing factor: it stops such factors from arising.
- acts through (BCSOR:013) BCSO:0792 Population-level intervention: the delivery vehicle.
- precedes (BCSOR:044) BCSO:0793 Primary prevention: Primary prevention's record asks for this ordering link.
- inhibits (BCSOR:111) BCSO:0788 Outcome disparity.
- indicator of (BCSOR:102) BCSO:0787 Incidence: the measurable effect is incidence much later.
- Incoming: Health promotion BCSO:0807 precedes and accompanies it.

## 7. Domain profile bindings
Not warranted: the class names policy and structural actions described in legal and policy instruments, which no clinical terminology codes.

## 8. Physiological exemplar
Tobacco control is the standard case: a cohort that never starts smoking never acquires the exposure that drives atherosclerosis, chronic obstructive pulmonary disease and lung cancer; the WHO Framework Convention on Tobacco Control sets the instruments (taxation, advertising bans, smoke-free laws) [S1, high]. Physiologically the exemplar is negative: the risk factor and the pathological process never begin [authoring judgment]. The haemorrhage exemplar's nearest counterpart is road and vehicle design that prevents high-energy crashes from occurring, rather than treating the injured [S4, moderate].

## 9. Failure and pathophysiology
The characteristic failure is attribution: the benefit is a non-event decades later, so effects are estimated from natural experiments and modelling with strong assumptions (A14), and programmes are vulnerable to being defunded because nothing visible happens [S2, high] [authoring judgment]. Interventions aimed at the population mean can shift the whole distribution while delivering little to any individual, Rose's prevention paradox, which weakens political support [S2, high].

## 10. Observables and measurement
Prevalence of the risk factor in successive birth cohorts, incidence of the downstream conditions over decades, policy implementation indicators, and distributional measures across subpopulations [S1, high] [S3, moderate]. Evaluation uses interrupted time series, difference-in-differences and synthetic controls rather than randomization [authoring judgment].

## 11. Temporal behaviour
Effects appear over years to decades, with a long lag between implementation and incidence change; once a hazardous condition is absent from an environment, the state is self-maintaining until the policy is reversed, so the class has regime character (A56) [S1, high] [authoring judgment].

## 12. Clinical reasoning use
Question: can this risk factor be stopped from existing at all, rather than managed in each person? For the clinician it reframes advocacy as part of care and explains why individual advice has small population effects. Ignoring it leaves the system permanently treating a risk factor it could have prevented from arising [S2, high].

## 13. Intervention and pharmacological evidence
Tobacco tax increases reduce consumption and uptake, and comprehensive smoke-free laws are associated with lower acute coronary event rates [Evidence: observational] [S1, high] [S3, moderate]. Eliminating industrial trans fats from the food supply is recommended by WHO, with modelled cardiovascular benefit [Evidence: guideline] [S5, moderate]. No pharmacological agent realizes this class: drugs act on people who already carry the risk factor [authoring judgment].

## 14. Non-biological realization
Secure-by-design choices and data governance that stop a class of vulnerability from ever being introduced: memory-safe languages, defaults that forbid unsafe configuration, and schemas that make an invalid state unrepresentable. The counterpart of the attribution problem is that prevented defects are never counted. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With risk factor prevalence p and relative risk RR, the population attributable fraction is PAF = p(RR − 1) / (1 + p(RR − 1)). Primary prevention lowers p from its current value; primordial prevention holds p near zero in a cohort, so the attainable benefit is the full PAF at the counterfactual prevalence p_cf that would have arisen. Effect estimation compares realized incidence with a modelled counterfactual trajectory, so the estimate is only as good as the counterfactual. [authoring judgment]

## 16. Parameters and ranges
- population attributable fraction for a prevented risk factor | PAF | p(RR − 1)/(1 + p(RR − 1)) | fraction | [S2, high]
- lag from policy implementation to measurable incidence change | t_lag_policy | years to decades | years | [authoring judgment]

## 17. Computational realization
A `PrimordialPrevention` plan `{risk_factor_prevented, population, instrument, baseline_prevalence, horizon, counterfactual_model, distributional_effect}`. RT08 (planner) places it at the top of an intervention hierarchy for a condition; RT05 (semantic validator) refuses an instance targeting a risk factor already prevalent in the population (that is primary prevention) and refuses an effect claim with no declared counterfactual; RT11 (monitor) tracks cohort risk-factor prevalence rather than individual outcomes. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Primordial prevention; the predicates evaluate one system's state and this class acts on a population's environment.

## 19. Executable check
`validate_primordial_prevention(x)` refuses an instance whose target risk factor is already prevalent in the population, refuses one with no declared counterfactual or horizon, and refuses an effect claim measured only at individual level.

## 20. Falsifier
If populations in which a risk factor was never allowed to emerge showed the same incidence of the downstream conditions as comparable populations where it emerged and was then reduced, the class's distinct value over primary prevention would be false.

## 21. Competency questions
- Does this risk factor already exist in the population, or can its emergence still be prevented?
- Which structural determinant must change, and by which instrument?
- Over what horizon and against which counterfactual will the effect be judged?

## 22. Axiom bindings
- A14 Causal-claim burden: a prevented-emergence claim states its counterfactual and evidence.
- A38 Goal plurality: upstream action serves several outcomes at once.
- A53 Scale binding: the effect is claimed at population scale.
- A56 Regime awareness: an environment without the hazard is a different regime, maintained only while the policy holds.

## 23. Source register
- S1: World Health Organization, 2003, WHO Framework Convention on Tobacco Control, WHO, Geneva.
- S2: Rose G, 1985, Sick individuals and sick populations, International Journal of Epidemiology 14(1):32 to 38.
- S3: Tan CE and Glantz SA, 2012, Association between smoke-free legislation and hospitalizations for cardiac, cerebrovascular, and respiratory diseases: a meta-analysis, Circulation 126(18):2177 to 2183.
- S4: World Health Organization, 2018, Global Status Report on Road Safety 2018, WHO, Geneva.
- S5: World Health Organization, 2018, REPLACE trans fat: an action package to eliminate industrially produced trans-fatty acids, WHO, Geneva.

## 24. Known gaps and limitations
Release finding: the boundary with Primary prevention BCSO:0793 depends on whether the risk factor "exists" in the population, which is a matter of degree (smoking prevalence is never exactly zero); the release gives no threshold, and the record carries baseline prevalence as the attribute that makes the judgment explicit. Primordial prevention and Health promotion BCSO:0807 share instruments and differ only in aim. The parent Preventive intervention is defined as reducing the probability or impact of future dysfunction, which fits, but the class acts on the environment rather than on the system that would suffer the dysfunction, and the release has no relation for "acts on the environment of". Wished relation: "prevents emergence of", stronger than inhibits, and "counterfactual of" between an effect estimate and its modelled comparison.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
