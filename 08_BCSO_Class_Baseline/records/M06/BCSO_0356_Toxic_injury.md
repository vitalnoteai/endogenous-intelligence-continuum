---
id: BCSO:0356
label: Toxic injury
module: M06
parent: BCSO:0343
constraints: A14, A21, A43, A53
predicates: none
links:
  - BCSOR:125 BCSO:0579 | has exposure: toxic injury requires exposure of the component to the agent over a declared interval
  - BCSOR:027 BCSO:0577 | the injury is moderated by clearance; reduced clearance raises exposure at the same input
  - BCSOR:027 BCSO:0590 | the injury is moderated by capacity-limited kinetics; once a handling pathway saturates, exposure rises disproportionately
  - BCSOR:026 BCSO:0610 | the injury may be mediated by a transformation product rather than the parent agent
  - BCSOR:024 BCSO:0342 | toxic injury causes damage, such as acute tubular injury from filtered myoglobin
  - BCSOR:126 BCSO:0135 | counteracted by: a corrective intervention that lowers exposure or blocks the toxic mechanism
---
# BCSO:0356 Toxic injury

## 1. Identity
ID BCSO:0356, label Toxic injury, module M06 Dysfunction & Pathology, release parent BCSO:0343 Injury, tier 2.
Release definition (RC-3.0 draft): "Injury caused by an agent whose interaction with components exceeds the system's detoxification or clearance capacity at the received dose."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process: injury whose stressor is an agent's interaction with components once handling capacity is exceeded. Parent Injury BCSO:0343 fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent (exogenous or endogenous), the exposure and its interval, the handling capacity exceeded, the components injured, and the damage. Myoglobin-induced acute kidney injury in rhabdomyolysis after crush or prolonged immobilization is the exemplar used here.
- Resource-deprivation injury BCSO:0355: injury from a supply shortfall. Test: is the stressor something present in excess, or something missing?
- Adverse effect BCSO:0149: any harmful outcome of an intervention. Test: toxic injury needs damage and an exceeded handling capacity; an adverse effect can be functional and transient.
- Off-target effect BCSO:0527: action at an unintended target. Test: off-target action may cause toxic injury but need not cause damage.
- Restoration injury BCSO:0344: injury from restoring a depleted quantity, not from an agent.

## 4. Necessary conditions
- An agent interacting with components.
- An exposure (received dose over an interval) at the site.
- A detoxification or clearance capacity that the exposure exceeds.
- Damage attributable to the agent.

## 5. Required attributes
- `agent_ref` (exogenous, endogenous), `exposure_ref` with metric and unit, `interval` (A02), `handling_capacity_ref` (clearance, conjugation, binding capacity), `components_injured[]`, `damage_ref[]`, `attribution_evidence`, `scale` (A53).

## 6. Connections
- is_a BCSO:0343 Injury (release parent).
- has exposure (BCSOR:125) BCSO:0579 Exposure.
- moderated by (BCSOR:027) BCSO:0577 Clearance and BCSO:0590 Capacity-limited kinetics.
- mediated by (BCSOR:026) BCSO:0610 Transformation product.
- causes (BCSOR:024) BCSO:0342 Damage.
- counteracted by (BCSOR:126) BCSO:0135 Corrective intervention.

## 7. Domain profile bindings
Not warranted: toxic injury is a domain-neutral mechanism class; codes for specific poisonings and toxic organ injuries belong in toxicology and nephrology profiles.

## 8. Physiological exemplar
After crush injury or prolonged immobilization, damaged muscle releases myoglobin into the circulation. Filtered myoglobin injures renal tubules through direct haem-protein toxicity, tubular obstruction and vasoconstriction, especially when the patient is volume-depleted and urine is acidic [S2, high]. This is an endogenous agent whose load exceeds the kidney's handling capacity [authoring judgment]. In general, toxicity depends on the dose received at the site relative to the system's capacity to detoxify and clear it [S1, high].

## 9. Failure and pathophysiology
Injury starts when exposure exceeds what binding, biotransformation and excretion can handle. Below that point the same agent may be harmless [S1, high]. Reduced clearance from hypoperfusion or kidney disease lowers the threshold, so the same input becomes toxic [S3, high]. The reasoning failure is to judge safety by the input alone and ignore the patient's clearance and exposure (A43) [authoring judgment].

## 10. Observables and measurement
Exposure markers (agent or marker concentration with unit and sampling time), organ injury markers (creatinine, urine output, liver enzymes) [S1, high]. In rhabdomyolysis, creatine kinase is markedly raised; a level above five times the upper reference limit is commonly used as a diagnostic criterion [S2, moderate].

## 11. Temporal behaviour
Latency from exposure to detectable injury ranges from hours to days, depending on the agent, the mechanism and the organ. Injury markers can lag exposure, so an early normal value does not exclude injury [S1, high].

## 12. Clinical reasoning use
Question: has exposure to this agent exceeded what this patient can handle, given their clearance? It directs action toward lowering exposure (stop the source, enhance elimination, antidote) and protecting the target organ. Ignoring clearance leads to toxicity at "normal" inputs in a patient whose clearance has fallen. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Rhabdomyolysis: early, aggressive intravenous fluid to maintain urine output is the main measure to prevent myoglobin-induced kidney injury [Evidence: expert consensus] [S2, moderate].
- In general, toxic injury is counteracted by stopping exposure, enhancing elimination or giving a specific antidote where one exists. The choice depends on the agent and is set by toxicology guidance [Evidence: expert consensus] [S1, moderate].

## 14. Non-biological realization
Data poisoning or malformed inputs that corrupt internal state once they exceed the sanitizing or validation capacity of the system [authoring judgment]. Mapping kind: functional (load exceeding handling capacity); TM0.

## 15. Mathematical representation
Site exposure C(t) follows dC/dt = input(t)/V − CL(C) · C / V, where CL may fall at high concentration (capacity-limited) [S3, high]. Damage accrues when C exceeds a handling threshold C_tox: dD/dt = k · max(0, C − C_tox). Because CL falls as concentration rises in saturable systems, exposure and damage can rise steeply for a small rise in input [authoring judgment].

## 16. Parameters and ranges
- creatine kinase level commonly used to diagnose rhabdomyolysis | CK_rhabdo | above 5 times upper reference limit | multiple of ULN | [S2, moderate]
- toxic site-concentration threshold | C_tox | agent-specific | agent concentration unit | [authoring judgment]
- clearance of the agent | CL_agent | agent-specific and patient-specific | L/h | [S3, high]

## 17. Computational realization
A `ToxicInjuryRisk` assessment linking an exposure record, a clearance estimate and organ injury markers. RT04 (type and unit checker) refuses exposure comparisons without matching units and sampling times; RT11 (monitor) re-evaluates risk when clearance changes (kidney or liver function falls); RT05 (semantic validator) refuses "no toxic injury" from an early normal marker within the known latency. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Toxic injury in its source basis. It bears on P007 ActionAdmissible through the hazards and contraindications attached to agents with low handling margins.

## 19. Executable check
`check_toxic(a)` refuses a toxic-injury record with no exposure measure or interval, refuses one that ignores a documented fall in clearance, and refuses to exclude injury on a marker drawn before the agent's known latency.

## 20. Falsifier
If damage of the same pattern occurred without exposure to the agent, or did not vary with exposure relative to handling capacity, the injury was not toxic injury by that agent.

## 21. Competency questions
- What exposure did the component receive, and did it exceed the system's handling capacity?
- Has the patient's clearance changed so that a usual input is now toxic?
- Is the parent agent or a transformation product causing the damage?

## 22. Axiom bindings
- A14 Causal-claim burden: attributing damage to an agent needs exposure, timing and mechanism, not co-occurrence.
- A21 Adverse response monitoring: organ injury markers are monitored alongside intended effects.
- A43 Unit compatibility: exposure and threshold comparisons need compatible units and sampling times.
- A53 Scale binding: toxicity is asserted at the site and organ where exposure occurs.

## 23. Source register
- S1: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; chapters on drug toxicity and poisoning; edition and page to confirm.
- S2: Bosch X, Poch E and Grau JM, 2009, Rhabdomyolysis and acute kidney injury, New England Journal of Medicine 361(1):62 to 72.
- S3: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams and Wilkins; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: "at the received dose" assumes a dose. Endogenous toxins such as myoglobin have a load, not a dose, so exposure is the better term. The definition also ties toxicity to exceeding clearance capacity, but some agents injure at any exposure without saturating a handling pathway, so profiles need to say how such agents fit. Numeric toxic thresholds for specific agents are deliberately left to toxicology profiles. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
