---
id: BCSO:0170
label: Complication
module: M10
parent: Outcome realization
constraints: A14, A21, A46
predicates: none
links:
  - BCSOR:044 BCSO:0188 | follows: a complication arises after, and from, the primary clinical condition
  - BCSOR:044 BCSO:0133 | follows: a complication can arise after an intervention that interacted with the primary condition
  - BCSOR:026 BCSO:0091 | mediated by: many complications arise through a cascade from the primary insult
  - BCSOR:037 BCSO:0126 | has severity: complications are graded for severity
  - BCSOR:025 BCSO:0155 | contributes to: a complication contributes to deterioration
  - BCSOR:022 BCSO:0171 | increases burden on: a complication adds to recovery debt
---
# BCSO:0170 Complication

## 1. Identity
ID BCSO:0170, label Complication, module M10 Response, Recovery & Prevention, RC-3.0 parent Outcome realization.
RC-3.0 definition: "An additional adverse realized condition, event, or failure arising from the primary condition or from the interaction of that condition with an intervention; where an intervention is the declared cause, Adverse effect applies instead."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A realized outcome (condition, event or failure) that is additional to, and arises from, a primary condition or from the interaction of that condition with an intervention. Harm whose declared cause is the intervention itself is an adverse effect, not a complication. Parent Outcome realization fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a new adverse condition traceable to the primary condition, or to that condition interacting with an intervention: abdominal compartment syndrome where massive resuscitation of haemorrhagic shock and the shock itself together produce it; acute kidney injury after prolonged hypotension.
- Adverse effect BCSO:0149: harm caused by an intervention or exposure. RC-3.0 gives the precedence rule: where an intervention is the declared cause, the class is Adverse effect. Test: is the declared cause the intervention on its own? Then adverse effect. Is it the primary condition, or that condition interacting with an intervention so that the harm follows from neither alone? Then complication.
- Secondary dysfunction BCSO:0093: a dysfunction caused by another; complication is broader (events, failures) and is framed relative to an episode of care.
- Recurrence BCSO:0162: the same dysfunction returning, not an additional one.
- Deterioration BCSO:0155: worsening of the system; a complication may cause it.

## 4. Necessary conditions
- A primary condition.
- A distinct, additional adverse condition, event or failure.
- A declared link (arising from) to the primary condition, or to the interaction of that condition with an intervention. Where the intervention is the declared cause on its own, the record is an adverse effect BCSO:0149 instead.

## 5. Required attributes
- `primary_condition_ref`, `intervention_refs[]`, `realization_ref`, `attribution` (condition, interaction), `causal_status`, `severity` with scale, `onset` (A02).

## 6. Connections
- is_a Outcome realization BCSO:0233 (release parent, M02).
- follows (BCSOR:044) BCSO:0188 Clinical condition: haemorrhagic shock.
- follows (BCSOR:044) BCSO:0133 Intervention: massive crystalloid resuscitation, as the partner in an interaction with the primary condition; an intervention that is the declared cause on its own takes the record to Adverse effect BCSO:0149.
- mediated by (BCSOR:026) BCSO:0091 Cascade: hypoperfusion, inflammation, capillary leak.
- has severity (BCSOR:037) BCSO:0126 Severity: graded by a declared scale such as Clavien-Dindo for surgical complications.
- contributes to (BCSOR:025) BCSO:0155 Deterioration.
- increases burden on (BCSOR:022) BCSO:0171 Recovery debt.

## 7. Domain profile bindings
In a surgical profile, complications are graded with the Clavien-Dindo classification (grades I to V by the therapy required) [S1, high]. In a critical care profile, abdominal compartment syndrome has a consensus definition [S2, high]. [authoring judgment]

## 8. Physiological exemplar
Abdominal compartment syndrome is defined as sustained intra-abdominal pressure above 20 mmHg with new organ dysfunction, and large-volume resuscitation is a recognised risk factor [S2, high]. Acute kidney injury after haemorrhagic shock arises from renal hypoperfusion [S3, high]. The lethal triad of hypothermia, acidosis and coagulopathy is an interaction of the primary haemorrhage with resuscitation [S4, high].

## 9. Failure and pathophysiology
Complications arise when the primary insult spreads through a cascade (ischaemia to organ injury), or when the insult and an intervention interact (haemorrhage plus large-volume resuscitation to compartment syndrome) [S2, high] [S4, high]. Harm from the intervention alone (fluid overload in a patient who was not bleeding) is an adverse effect. The reasoning failure is attributing every such harm to the disease (missing a preventable intervention harm) or to the intervention (missing the disease course); RC-3.0 settles which class is used once the cause is declared.

## 10. Observables and measurement
Complication-specific: intra-abdominal pressure by bladder pressure (mmHg), creatinine and urine output for AKI, temperature (°C), pH, coagulation tests; severity graded by a declared scale [S1, high] [S2, high] [S3, high].

## 11. Temporal behaviour
From hours (compartment syndrome during resuscitation) to days (AKI, infection) after the primary insult [S2, high] [S3, high].

## 12. Clinical reasoning use
Question: is this new problem part of the disease's course, a harm of treatment, or both, and what does that change? Ignoring the class merges complications into the primary diagnosis and loses the chance to prevent them [authoring judgment].

## 13. Intervention and pharmacological evidence
Limiting crystalloid in bleeding trauma patients and early use of blood products are recommended in part to reduce dilutional coagulopathy and resuscitation-related complications [Evidence: guideline] [S4, high]. Monitoring intra-abdominal pressure in patients at risk is recommended by consensus [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
During recovery from a database outage, a failover script corrupts a replica, adding a second incident to the first [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Comp = (h, P, a, c, s, t): realized harm h, primary condition or intervention set P, attribution a ∈ {condition, interaction}, causal status c, severity s, onset t > t_P. Interaction attribution holds when h is more likely under both than under either alone: P(h | P_c, P_i) > max(P(h | P_c), P(h | P_i)). [authoring judgment]

## 16. Parameters and ranges
- intra-abdominal pressure threshold for abdominal compartment syndrome, with new organ dysfunction | IAP | above 20 | mmHg | [S2, high]
- Clavien-Dindo grades | CD | I to V | ordinal grade | [S1, high]

## 17. Computational realization
A `Complication` outcome realization with attribution and causal status. RT11 (monitor) watches the complication channels declared for the primary condition and the interventions; RT05 (semantic validator) refuses an attribution to the intervention alone and sends the record to Adverse effect BCSO:0149, and refuses an interaction attribution with no causal status; RT08 (planner) revises the plan, and recovery debt is updated [S5, high]. [authoring judgment]

## 18. Predicate roles
No release predicate names Complication in its source basis. An active complication can make P009 Recovered FALSE through its Safety, BurdenAcceptable or ResidualDeficitAcceptable terms [S6, high]. [authoring judgment]

## 19. Executable check
`complication(harm, primary, attribution)` refuses a record with no primary condition, no attribution, or onset before the primary condition; it refuses an attribution to an intervention alone, which belongs to Adverse effect BCSO:0149; and it refuses to classify a recurrence of the same dysfunction as a complication.

## 20. Falsifier
If conditions recorded as complications of a primary condition were no more frequent in patients with that condition than in matched patients without it, the "arising from" link is not supported.

## 21. Competency questions
- Did this new problem arise from the primary condition, or from its interaction with an intervention, or is the intervention the declared cause, making it an adverse effect?
- How severe is it, and what therapy does it require?
- Does it reset the recovery criteria or horizon?

## 22. Axiom bindings
- A14 Causal-claim burden: "arising from" is a causal claim with a declared model and status.
- A21 Adverse response monitoring: complications are monitored alongside benefit.
- A46 Outcome realization distinction: the complication as realized is distinct from its assessment as harm.

## 23. Source register
- S1: Dindo D, Demartines N and Clavien PA, 2004, Classification of surgical complications: a new proposal with evaluation in a cohort of 6336 patients and results of a survey, Annals of Surgery 240(2):205 to 213.
- S2: Kirkpatrick AW et al., 2013, Intra-abdominal hypertension and the abdominal compartment syndrome: updated consensus definitions and clinical practice guidelines from the World Society of the Abdominal Compartment Syndrome, Intensive Care Medicine 39(7):1190 to 1206.
- S3: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO Clinical Practice Guideline for Acute Kidney Injury, Kidney International Supplements 2(1):1 to 138.
- S4: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009.

## 24. Known gaps and limitations
RC-3.0 C063 narrowed this definition to harm arising from the primary condition or from condition-intervention interaction, so the precedence against Adverse effect BCSO:0149 is now stated in the release rather than left to the profile; what remains open is how interaction is established, which this record carries as the probability test in field 15. There is no "arises from" relation, so the link is carried by precedes/follows plus mediated by, which loses the causal reading.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
