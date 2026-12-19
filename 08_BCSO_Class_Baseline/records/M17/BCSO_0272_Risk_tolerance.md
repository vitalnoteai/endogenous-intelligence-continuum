---
id: BCSO:0272
label: Risk tolerance
module: M17
parent: Information content entity
constraints: A25, A32, A36, A51
predicates: none
links:
  - BCSOR:053 BCSO:0174 | authorized by: only a named authority may set or relax a risk tolerance
  - BCSOR:059 BCSO:0179 | governed by: a tolerance sits within an institutional or regulatory policy
  - BCSOR:018 BCSO:0181 | constrained by: no tolerance can accept violation of a safety invariant
  - BCSOR:064 BCSO:0130 | maps to: a declared tolerance is operationalized as a decision threshold
  - BCSOR:031 BCSO:0109 | has provenance: who declared the tolerance, for which context, and when
---
# BCSO:0272 Risk tolerance

## 1. Identity
ID BCSO:0272, label Risk tolerance, module M17 Decision, Objective & Value Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A declared acceptable range or attitude toward uncertainty, probability, and consequence for a decision context. An instance declares whether it holds an acceptable range (a constraint) or an attitude (utility curvature)."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a declaration of how much uncertainty or probability of adverse consequence is acceptable, or of an attitude (averse, neutral, seeking) toward it. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the decision context, the risk measured, the declaring authority, and whether it holds an acceptable range (a constraint) or an attitude (utility curvature); RC-3.0 requires that declaration because the two validate differently. "Accept up to 25 to 35 percent overtriage to keep undertriage of major trauma below 5 percent" is one, in the range form.
- Risk BCSO:0129: the estimated probability and consequence. Tolerance is how much of it is acceptable; the same risk can be tolerable in one context and not in another.
- Decision threshold BCSO:0130: the operational cut-off. A tolerance maps to a threshold, but a threshold can also come from a loss ratio with no stated tolerance.
- Safety margin BCSO:0060: a distance to a boundary in state space. Risk tolerance is a declared acceptability, not a distance.
- Safety invariant BCSO:0181: a hard limit with no tolerance; risk tolerance governs only what invariants leave open (A32).
- Preference BCSO:0271: a general ordering; risk tolerance is the part about gambles, given its own class.

## 4. Necessary conditions
- A decision context.
- A named risk (event, probability, consequence) or class of uncertainty.
- A declared range or attitude. Remove it and the context has risk but no tolerance.
- A declaring authority. An undeclared tolerance is still applied implicitly by whoever decides, which is what the class exists to expose.

## 5. Required attributes
- `context_ref`, `risk_ref`, `metric` (probability, rate, expected loss, tail measure), `form` (range or attitude), `acceptable_range` or `attitude` as the form requires, `unit`, `declared_by` (authority), `policy_ref`, `reversibility_class` (A36), `valid_from`, `review_by`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- authorized by (BCSOR:053) BCSO:0174 Authority: the trauma system's medical director sets triage tolerances.
- governed by (BCSOR:059) BCSO:0179 Policy: the regional trauma triage policy.
- constrained by (BCSOR:018) BCSO:0181 Safety invariant: no tolerance permits issuing ABO-incompatible red cells.
- maps to (BCSOR:064) BCSO:0130 Decision threshold: a tolerance for missed massive-transfusion need maps to a lower activation threshold on a prediction score.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: committee minutes and version.
- Incoming: holders link here with has risk tolerance (BCSOR:092); Decision policy BCSO:0274 does.

## 7. Domain profile bindings
Medical device profile: ISO 14971 requires the manufacturer to define criteria for risk acceptability, which corresponds to this class for device risks [S1, moderate]. Other domains have no clean code. [authoring judgment]

## 8. Physiological exemplar
Trauma systems accept deliberate overtriage to limit undertriage: the American College of Surgeons Committee on Trauma has set targets of undertriage at or below 5 percent with overtriage of 25 to 35 percent accepted [S2, moderate]. The asymmetry follows the physiology: a patient in compensated class II haemorrhage can look stable on blood pressure while losing volume, and a missed patient may decompensate before reaching definitive care [S3, high].

## 9. Failure and pathophysiology
Reasoning fails when tolerance is implicit, so each clinician applies a different one; when tolerance set for one context (a mature trauma centre with blood on site) is carried into another (a remote site with hours to transfer); when a tolerance is relaxed without authority; and when risk attitude is confused with risk estimate, so a frightening estimate is lowered instead of the tolerance being stated [S4, moderate] [authoring judgment].

## 10. Observables and measurement
Tolerance is declared, not measured. Its adherence is audited through the observed rates it targets: undertriage and overtriage proportions in trauma registry data, transfusion wastage, adverse event rates per period [S2, moderate]. Individual risk attitude can be elicited with lottery choices or standard gamble. [authoring judgment]

## 11. Temporal behaviour
A tolerance holds for a declared period and is reviewed; it can tighten after an incident or loosen as capacity improves. Within one episode, a patient's or clinician's tolerance may change as the situation worsens, for example accepting a higher procedural risk when the alternative is death from haemorrhage. [authoring judgment]

## 12. Clinical reasoning use
Question: how much chance of this bad outcome are we willing to accept here, and who said so? The error from ignoring the class is hidden variation: two teams look at the same risk and act differently because their tolerances differ and neither is stated. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: risk tolerance is a governance declaration, and no clinical intervention acts on it directly.

## 14. Non-biological realization
A bank's declared risk appetite, such as a value-at-risk limit for a trading desk, or an error budget for a software service. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Either a constraint ρ(X) ≤ τ, where ρ is a declared risk measure (probability of an event, expected loss, or a tail measure such as conditional value at risk) and τ the tolerance, or an attitude encoded in the curvature of a utility function, with the Arrow–Pratt coefficient r(x) = −U''(x)/U'(x) > 0 for risk aversion [S5, high]. A tiered tolerance (intolerable above τ_high, broadly acceptable below τ_low, reduce as low as reasonably practicable between) is the ALARP form [S4, moderate].

## 16. Parameters and ranges
- undertriage target for major trauma | UT_max | 5 or less | percent | [S2, moderate]
- accepted overtriage to meet the undertriage target | OT_acc | 25 to 35 | percent | [S2, moderate]
- individual annual fatality risk at the boundary of broadly acceptable, UK framework | τ_low | about 1 in 1,000,000 | per year | [S4, moderate]

## 17. Computational realization
A `RiskTolerance` record linked to a context, a risk metric, an authority and a policy. RT09 reads it when it evaluates whether an action's estimated risk is acceptable; a tolerance never overrides a safety invariant (A32), and changing a tolerance is an authority-gated mutation (A25) logged by RT12. A missing tolerance in a context that requires one leads to escalation, not to a default. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names risk tolerance in its source basis or takes it directly as an argument.

## 19. Executable check
`validate_risk_tolerance(t)` confirms context, risk metric, range or attitude with unit, authority and review date. It refuses a tolerance with no declaring authority, refuses an instance that does not declare whether it holds a range or an attitude, refuses a tolerance that would accept violation of an active safety invariant, and refuses reuse of a tolerance outside its declared context without review.

## 20. Falsifier
If declaring and auditing a tolerance produced no reduction in unexplained variation of decisions on the same risk compared with leaving tolerance implicit, the explicit class would add nothing for that context.

## 21. Competency questions
- What level of this risk is acceptable in this context, and who set it?
- Which decision threshold does the tolerance imply?
- Does any action rely on a tolerance that conflicts with a safety invariant?

## 22. Axiom bindings
- A25 Authority before mutation: setting or relaxing a tolerance is gated by authority.
- A32 Safety priority: safety invariants dominate any declared tolerance.
- A36 Reversibility awareness: tolerance should be tighter for irreversible consequences.
- A51 Decision objective explicitness: a normative recommendation identifies the policy and authority, including the tolerance applied.

## 23. Source register
- S1: International Organization for Standardization, ISO 14971:2019, Medical devices: application of risk management to medical devices, 3rd edition, 2019 (clause not verified); verified 2026-12-18.
- S2: American College of Surgeons Committee on Trauma, Resources for Optimal Care of the Injured Patient 2014, American College of Surgeons, Chicago (chapter/page not verified; the undertriage and overtriage targets were confirmed through a secondary citation of this edition, PMC5732627, not in the primary text); verified 2026-12-18.
- S3: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter (chapter/page not verified); verified 2026-12-18.
- S4: Health and Safety Executive, 2001, Reducing risks, protecting people: HSE's decision-making process, HSE Books, ISBN 0 7176 2151 0 (paragraph not verified; the 1 in 1,000,000 per year figure in field 16 could not be read in the accessible copy); verified 2026-12-18.
- S5: Pratt JW, 1964, Risk aversion in the small and in the large, Econometrica 32(1/2):122 to 136.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): there is no relation from a tolerance to the Risk BCSO:0129 it applies to; that tie is an attribute. The link to Decision threshold BCSO:0130 uses maps to (BCSOR:064), a translation relation, because no "operationalized as" relation exists. RC-3.0 C046 requires each instance to declare whether it holds an acceptable range (a constraint) or an attitude (utility curvature), so the two objects are separated at instance level in the release rather than left to profiles; they still validate differently, a range by checking the risk measure against the bound and an attitude by elicitation against a utility curve. Triage targets are programme-level and vary between trauma systems.
Source check 2026-12-18: the 2014 ACS COT undertriage target is 5 percent or less (the record said below 5), confirmed only through a secondary citation; the HSE broadly acceptable boundary of 1 in 1,000,000 per year was not readable in the accessible copy of R2P2 and stays unverified at paragraph level.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
