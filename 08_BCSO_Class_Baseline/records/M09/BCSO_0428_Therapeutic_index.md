---
id: BCSO:0428
label: Therapeutic index
module: M09
parent: Information content entity
constraints: A12, A45, A53
predicates: none
links:
  - BCSOR:101 BCSO:0556 | derived from: the index is the ratio of two medians, TD50 and ED50, read from quantal dose-response curves
  - BCSOR:103 BCSO:0574 | is about: the index describes one administered agent, for named endpoints, route and population
  - BCSOR:102 BCSO:0060 | indicator of: the index is a crude population-level indicator of an agent's safety margin
  - BCSOR:066 BCSO:0213 | the index holds only for the endpoints, route, population and time window from which its medians came
---
# BCSO:0428 Therapeutic index

## 1. Identity
ID BCSO:0428, label Therapeutic index, module M09 Intervention & Treatment Logic, release parent Information content entity.
Release definition (RC-3.0 draft, Tier 2): "The ratio of the dose producing toxicity to the dose producing the desired effect in a population, conventionally TD50/ED50."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a derived number summarizing two population dose-response curves. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the toxic and effective endpoints, the population, the route and the two medians. In animal work the toxic median is often LD50, giving LD50/ED50 [S2, high]. Drugs commonly described as narrow-index include digoxin, lithium, warfarin and aminoglycosides, which is why they are monitored by level [S2, high].
- Therapeutic window BCSO:0152: an exposure range in which a patient benefits without unacceptable toxicity. The index is a population ratio of median doses; the window is a concentration range applied to individuals.
- Safety margin BCSO:0060: the general class of distance from failure; the index is one crude indicator of it.
- Quantal dose-response relationship BCSO:0556: the curves the medians come from.
- Potency BCSO:0530: position of one curve; the index compares two curves of the same agent.

## 4. Necessary conditions
- An effective endpoint and a toxic endpoint, each defined as all-or-none.
- Quantal dose-response data for each in a named population.
- A ratio of the toxic median to the effective median, on the same dose scale and route.

## 5. Required attributes
- `agent_ref`, `effective_endpoint`, `toxic_endpoint`, `population`, `route`, `ED50` and `TD50` (or LD50) with intervals, `ratio`, `slopes` of both curves, `alternative_margin` (for example TD1/ED99), `source`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- derived from (BCSOR:101) BCSO:0556 Quantal dose-response relationship: TD50 and ED50.
- is about (BCSOR:103) BCSO:0574 Administered agent.
- indicator of (BCSOR:102) BCSO:0060 Safety margin.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: endpoints, route, population and window.

## 7. Domain profile bindings
In a US regulatory profile, the narrow therapeutic index concept used for bioequivalence includes less than a 2-fold difference between median lethal and median effective doses among its criteria [S3, moderate]. The neutral class carries no code.

## 8. Physiological exemplar
Noradrenaline in shock has no useful therapeutic index: it is titrated to a response (MAP 65 mmHg) and its toxicity (ischaemia, arrhythmia) depends on the patient's state and dose trajectory, so safety is managed by titration and monitoring rather than by a fixed ratio [S4, high] [authoring judgment]. Digoxin shows the use of the index: its narrow margin is why it is dosed with level monitoring and why interactions and renal impairment that raise its exposure are dangerous [S2, high].

## 9. Failure and pathophysiology
Reasoning fails when the index is read as an individual safety guarantee: a large TD50/ED50 can coexist with overlap between the upper tail of the effective curve and the lower tail of the toxic curve when the curves have different slopes [S2, high] [S5, high]. It also fails when indices from animal lethality are applied to human toxic endpoints, and when the toxic endpoint chosen is not the one that limits use [S5, high].

## 10. Observables and measurement
Proportions responding at each dose for both endpoints, fitted medians with intervals, and slopes; modern drug development often expresses the index on exposure (TE50/EE50, using AUC or Cmax) rather than dose [S5, high].

## 11. Temporal behaviour
An index is static for a given study, but the toxic median depends on the observation window (chronic toxicity appears at lower doses than acute) and the index of a drug can narrow when clearance falls, since dose-based medians assume normal disposition [S5, high] [authoring judgment].

## 12. Clinical reasoning use
Question: how much room does this agent leave between the dose that works and the dose that harms, in this population, and does that call for level monitoring? Ignoring the class misses why some drugs need tight monitoring; the why_needed draft (single-number safety comparison complementing the therapeutic window) holds, with the caveat that one number is crude [S1, high].

## 13. Intervention and pharmacological evidence
Narrow-index drugs are dosed with concentration monitoring and stricter bioequivalence standards [Evidence: guideline] [S3, moderate] [S2, high]. Exposure-based indices and margins are preferred in modern drug development [Evidence: expert consensus] [S5, high].

## 14. Non-biological realization
The ratio between the edit size that breaks a model and the edit size that achieves the intended change (for example the learning rate at which fine-tuning diverges over the rate that gives the target improvement). The release note gives the safety ratio of an edit [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
TI = TD50/ED50, both from quantal curves P_eff(D) and P_tox(D) on the same dose scale [S2, high]. A margin robust to slope differences is the certain safety factor CSF = TD1/ED99 [S2, high]. On exposure: TI_exp = TE50/EE50 using AUC or Cmax [S5, high].

## 16. Parameters and ranges
- therapeutic index formula | TI | TD50/ED50 | dimensionless | [S2, high]
- certain safety factor | CSF | TD1/ED99 | dimensionless | [S2, high]
- LD50 to ED50 ratio among the US narrow therapeutic index criteria | TI_NTI_threshold | below 2 | dimensionless | [S3, moderate]

## 17. Computational realization
A `TherapeuticIndex` attribute on an agent, with its endpoints, population and source. RT05 (semantic validator) refuses an index without both endpoints and a population; RT08 (planner) attaches a level-monitoring requirement to agents flagged as narrow-index in the profile; RT04 (type and unit checker) refuses a ratio of medians on different dose scales or routes (A43 through the dose units). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names the therapeutic index; it informs P007 ActionAdmissible only through the monitoring and safety requirements a profile attaches to narrow-index agents.

## 19. Executable check
`validate_ti(t)` refuses an index without named effective and toxic endpoints, a population and a route; refuses a ratio computed across different routes or dose scales; and refuses to use an index as an individual dose limit in place of the therapeutic window.

## 20. Falsifier
If agents classed as narrow-index (digoxin, lithium) showed toxicity no more often under unmonitored dosing than agents classed as wide-index, the index would not be carrying the safety information this record assigns it.

## 21. Competency questions
- What are the effective and toxic endpoints, and what is the ratio of their medians in this population?
- Do the curves' tails overlap even if the ratio is large?
- Does the agent's index call for concentration monitoring?

## 22. Axiom bindings
- A12 Uncertainty explicitness: both medians carry intervals and the ratio inherits them.
- A45 Reference contextuality: the index names the population and endpoints it comes from.
- A53 Scale binding: it is a population-scale statement, not a per-patient limit.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0428.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapter on pharmacodynamics (quantal dose-response, therapeutic index) and on digoxin; edition and page to confirm.
- S3: US Code of Federal Regulations, Title 21, Part 320, section 320.33(c), criteria for narrow therapeutic ratio (current edition and exact wording to confirm).
- S4: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Muller PY and Milton MN, 2012, The determination and interpretation of the therapeutic index in drug development, Nature Reviews Drug Discovery 11(10):751 to 761.

## 24. Known gaps and limitations
Release finding: the definition is dose-based; modern practice uses exposure-based indices (TE50/EE50), and the definition could allow both. Median toxic dose and Median effective dose are Tier 3 classes (BCSO:0567 and BCSO:0566); wanted links: BCSOR:101 derived from BCSO:0566 and BCSO:0567, Tier 3. The 21 CFR 320.33(c) criterion is quoted from knowledge and graded moderate. The relation to Therapeutic window BCSO:0152 has no fitting relation ("complements" is not a relation); it is stated in field 3 only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
