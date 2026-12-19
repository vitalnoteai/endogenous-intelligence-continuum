---
id: BCSO:0164
label: Recurrence-prevention
module: M10
parent: Preventive intervention
constraints: A14, A16, A21, A49
predicates: none
links:
  - BCSOR:052 BCSO:0163 | reduces recurrence risk: the intervention is intended to lower the probability or severity of recurrence
  - BCSOR:039 BCSO:0086 | targets: the intervention acts on maintaining factors that keep the dysfunction likely
  - BCSOR:039 BCSO:0084 | targets: the intervention may act on predisposing vulnerabilities
  - BCSOR:040 BCSO:0140 | justified by: each prevention step rests on a stated rationale and evidence
  - BCSOR:048 BCSO:0149 | has adverse effect: prevention carries its own harms, monitored concurrently
  - BCSOR:066 BCSO:0232 | has boundary condition: the effect is claimed only over a declared horizon
---
# BCSO:0164 Recurrence-prevention

## 1. Identity
ID BCSO:0164, label Recurrence-prevention, module M10 Response, Recovery & Prevention, RC-3.0 parent Preventive intervention.
RC-3.0 definition: "Intervention intended to modify causes, vulnerabilities, exposures, or maintaining factors to reduce the probability or severity of recurrence over a declared horizon."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A planned process (intervention) directed at the future. Parent Preventive intervention BCSO:0134 fits. [authoring judgment]

## 3. Scope and distinctions
An instance targets a cause, vulnerability, exposure or maintaining factor of a dysfunction that has already occurred, to lower recurrence over a declared horizon: Helicobacter pylori eradication and NSAID withdrawal after a bleeding peptic ulcer.
- Preventive intervention BCSO:0134: prevents a first occurrence as well. Test: has the dysfunction already manifested?
- Corrective intervention BCSO:0135: fixes the current episode (endoscopic haemostasis). Test: does it act on the present episode or the next one?
- Recurrence risk BCSO:0163: the quantity this intervention aims to reduce.

## 4. Necessary conditions
- A previously manifested dysfunction.
- A named target: cause, vulnerability, exposure or maintaining factor.
- A declared horizon over which the reduction is claimed.
- A rationale linking the target to recurrence.

## 5. Required attributes
- `prior_dysfunction_ref`, `targets[]`, `rationale_ref`, `expected_risk_reduction` with estimand and uncertainty (A49), `horizon`, `harm_watch[]` (A21), `adherence_plan`, `review_points`.

## 6. Connections
- is_a Preventive intervention BCSO:0134 (release parent, M09).
- reduces recurrence risk (BCSOR:052) BCSO:0163 Recurrence risk.
- targets (BCSOR:039) BCSO:0086 Maintaining factor: H. pylori infection, NSAID use.
- targets (BCSOR:039) BCSO:0084 Predisposing factor: anticoagulation intensity reviewed.
- justified by (BCSOR:040) BCSO:0140 Intervention rationale.
- has adverse effect (BCSOR:048) BCSO:0149 Adverse effect: antibiotic side effects, thrombosis risk if antithrombotic therapy is stopped.
- has boundary condition (BCSOR:066) BCSO:0232 Outcome horizon.

## 7. Domain profile bindings
Not warranted: recurrence-prevention is a role an intervention plays relative to a prior event, and the specific interventions carry their own codes in clinical profiles.

## 8. Physiological exemplar
After peptic ulcer bleeding, guidelines recommend testing for and eradicating H. pylori, avoiding NSAIDs where possible, and using proton-pump inhibitor cotherapy when antithrombotic or NSAID therapy must continue [S1, high]. A Cochrane review found eradication therapy more effective than antisecretory therapy without eradication in preventing recurrent ulcer bleeding [S2, high].

## 9. Failure and pathophysiology
Prevention fails when the wrong factor is targeted (H. pylori-negative ulcer from occult NSAID use), when adherence is poor, when eradication is not confirmed, or when stopping an antithrombotic prevents rebleeding at the cost of a thrombotic event [S1, high] [authoring judgment].

## 10. Observables and measurement
Target status (H. pylori test of cure, medication reconciliation), adherence, and recurrence events over the horizon; harms are observed concurrently [S1, high].

## 11. Temporal behaviour
Started during or after recovery and continued for the declared horizon; some measures are one-off (eradication course), others ongoing (PPI cotherapy with long-term antiplatelet therapy) [S1, high].

## 12. Clinical reasoning use
Question: what keeps this dysfunction likely to come back, and what can we change? Ignoring the class treats each episode in isolation, which is how preventable recurrence happens [authoring judgment].

## 13. Intervention and pharmacological evidence
H. pylori eradication reduces recurrent ulcer bleeding compared with antisecretory therapy alone [Evidence: RCT] [S2, high]. Testing for and treating H. pylori after ulcer bleeding, and PPI cotherapy when antithrombotics continue, are recommended [Evidence: guideline] [S1, high].

## 14. Non-biological realization
After an outage caused by an expired TLS certificate, adding automated renewal and expiry alerts: an intervention on the maintaining factor over a declared horizon [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Effect over horizon H: ΔR(H) = R(H | do(no prevention)) − R(H | do(prevention)), with risk ratio RR = R(H | do(prevention)) / R(H | do(no prevention)); a claim names the estimand, population, contrast, outcome, horizon, estimator and uncertainty (A49). [authoring judgment]

## 16. Parameters and ranges
- horizon over which effect is claimed | H | profile-defined, months to years for ulcer rebleeding | months | [authoring judgment]

## 17. Computational realization
A `RecurrencePrevention` intervention linked to the recurrence-risk estimate it should lower. RT08 (planner) proposes it from modifiable modifiers of the risk; RT09 (assurance kernel) checks admissibility, including harm trade-offs; RT11 (monitor) tracks target status (test of cure) and recurrence over the horizon [S3, high]. [authoring judgment]

## 18. Predicate roles
No release predicate names this class in its source basis. As an intervention it is subject to P007 ActionAdmissible and P018 MechanismMatched (its target must link to a maintained mechanism, and proxy improvement such as a negative test alone is not proof of reduced recurrence) [S4, high]. [authoring judgment]

## 19. Executable check
`recurrence_prevention(prior, targets, rationale, horizon)` refuses an intervention with no prior manifested dysfunction, no named target, no horizon, or no harm watch; it refuses a claimed risk reduction with no estimand.

## 20. Falsifier
If recurrence rates over the declared horizon are no lower among those receiving the intervention than among comparable people who did not, under an adequate comparison, the intervention does not prevent recurrence in that setting.

## 21. Competency questions
- Which cause, vulnerability, exposure or maintaining factor does this intervention target?
- How much does it reduce recurrence over the horizon, and with what harms?
- Has the target actually been modified (for example, eradication confirmed)?

## 22. Axiom bindings
- A14 Causal-claim burden: a claimed risk reduction names its causal model and evidence.
- A16 Intervention rationale: target, rationale, expected response and monitoring are referenced.
- A21 Adverse response monitoring: harms of prevention are monitored alongside benefit.
- A49 Estimand declaration: the risk-reduction estimate names estimand, population, contrast, outcome, horizon and uncertainty.

## 23. Source register
- S1: Laine L, Barkun AN, Saltzman JR, Martel M and Leontiadis GI, 2021, ACG Clinical Guideline: Upper Gastrointestinal and Ulcer Bleeding, American Journal of Gastroenterology 116(5):899 to 917.
- S2: Gisbert JP et al., 2004, H. pylori eradication therapy vs. antisecretory non-eradication therapy (with or without long-term maintenance antisecretory therapy) for the prevention of recurrent bleeding from peptic ulcer, Cochrane Database of Systematic Reviews 2004(2):CD004062.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007 and P018.

## 24. Known gaps and limitations
The label "Recurrence-prevention" is hyphenated in the release registry; the file name drops the hyphen as record_path() requires. The definition includes reducing severity of recurrence, but BCSOR:052 names only risk; there is no relation for severity reduction. The haemorrhage exemplar is gastrointestinal rather than traumatic, because trauma haemorrhage has little recurrence-prevention evidence.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
