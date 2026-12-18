---
id: BCSO:0275
label: Value of information
module: M17
parent: Quality
constraints: A11, A12, A39
predicates: none
links:
  - BCSOR:089 BCSO:0267 | has utility: value of information is expressed in the units of a declared utility or loss
  - BCSOR:026 BCSO:0273 | mediated by: information improves outcomes only through the decision rule that acts on it
  - BCSOR:032 BCSO:0104 | has uncertainty: the value depends on current uncertainty and on the model of what the test will show
  - BCSOR:018 BCSO:0231 | constrained by: information has value only if it arrives within the decision horizon
  - BCSOR:071 BCSO:0227 | has latency: time to obtain the information subtracts from its value when delay is costly
---
# BCSO:0275 Value of information

## 1. Identity
ID BCSO:0275, label Value of information, module M17 Decision, Objective & Value Semantics, RC-3.0 parent Quality.
RC-3.0 definition: "Expected or realized improvement in decision quality attributable to obtaining additional information before action, which does not follow from uncertainty reduction alone."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a candidate information source (a test, an observation, a delay to gather data) relative to a specific decision. It exists only relative to a decision problem, a utility or loss, and current uncertainty. Parent Quality fits, as a relational quality. [authoring judgment]

## 3. Scope and distinctions
An instance names the information source, the decision it informs, the utility or loss, the prior uncertainty, and whether the value is expected (before obtaining) or realized (after). "The expected value of a FAST scan in a hypotensive blunt trauma patient, for the choice between laparotomy and further imaging" is one.
- Information gain BCSO:0131: reduction in uncertainty (for example entropy). Information can reduce uncertainty a great deal and have zero value of information if no possible result would change the action.
- Diagnostic test BCSO:0119: the planned process. Value of information is a quality of the test for a decision, not the test.
- Evidence sufficiency BCSO:0103: whether evidence meets a profile threshold for a use. Value of information asks whether more evidence is worth getting.
- Benefit BCSO:0269: an assessment of favorable consequence of an intervention; value of information is the improvement in the decision, not in the patient directly.

## 4. Necessary conditions
- A pending decision with at least two actions.
- Uncertainty that the information could reduce.
- At least one possible result that would change the chosen action. If no result could change it, the value is zero.

## 5. Required attributes
- `information_source_ref`, `decision_ref`, `action_set`, `utility_or_loss_ref`, `prior` or belief state, `result_model` (likelihoods), `kind` (expected or realized; perfect or sample), `cost` and `latency`, `horizon`, `value` with unit, `uncertainty`.

## 6. Connections
- is_a Quality (release parent, upper level).
- has utility (BCSOR:089) BCSO:0267 Utility: value of information is the gain in expected utility from deciding after the result.
- mediated by (BCSOR:026) BCSO:0273 Decision rule: a positive FAST leads to laparotomy under the trauma rule; a result the rule ignores has no value.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the value depends on how uncertain the source of bleeding is before the scan.
- constrained by (BCSOR:018) BCSO:0231 Decision horizon: a CT result that arrives after the patient has deteriorated has no value for the decision it was meant for.
- has latency (BCSOR:071) BCSO:0227 Latency: minutes in the scanner are minutes without haemorrhage control.

## 7. Domain profile bindings
Not warranted: value of information is a decision-analytic quantity with no clinical terminology code or standard identifier.

## 8. Physiological exemplar
In a haemodynamically unstable blunt trauma patient, FAST at the bedside has high value of information: a positive result for intraperitoneal fluid directs the patient to laparotomy, and it takes minutes without moving the patient [S1, high]. CT gives more information but has lower net value for the unstable patient because transfer and scanning delay haemorrhage control, and guidelines advise against CT for patients who do not respond to resuscitation [S1, high]. An early haemoglobin has low value for estimating acute blood loss because the concentration falls only after haemodilution and fluid administration [S1, high].

## 9. Failure and pathophysiology
Reasoning fails when tests are ordered for information gain with no decision they could change, when the cost of delay is left out (the unstable patient sent to CT), and when a test is skipped because its result seemed predictable although a surprising result would change management [S2, high] [authoring judgment]. Another failure is computing value from a wrong model of the decision, which overstates or understates it (A39). [authoring judgment]

## 10. Observables and measurement
Not directly observable. Expected value of information is computed from a decision model; realized value is estimated after the fact by comparing the decision taken with the one that would have been taken without the information. Units are those of the utility or loss: quality-adjusted life years, money, or expected deaths averted [S3, high].

## 11. Temporal behaviour
Value falls with latency when delay is costly and is zero once the decision has been made or the horizon has passed. It also falls as uncertainty is resolved by other sources. In haemorrhage, the value of waiting for a laboratory result shrinks minute by minute as the patient moves along the shock trajectory. [authoring judgment]

## 12. Clinical reasoning use
Question: is it worth getting this information before acting, given what it costs and how long it takes? The error from ignoring the class is the test that delays action without changing it, and its opposite, acting without a quick test that would have changed the decision. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: value of information is a decision quantity, and no drug or procedure acts on it; the tests it values carry their own evidence.

## 14. Non-biological realization
Active learning that chooses which unlabelled example to label next, or sensor scheduling that decides which reading to take before an autonomous vehicle commits to a manoeuvre. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With actions a, uncertain state θ with prior p, utility U and information Y with likelihood p(y | θ):
EVSI = E_y[max_a E_{θ|y} U(a, θ)] − max_a E_θ U(a, θ), and the expected value of perfect information EVPI = E_θ[max_a U(a, θ)] − max_a E_θ U(a, θ) [S3, high] [S4, high]. For a Bayesian decision maker and costless information, EVSI ≥ 0 and EVSI ≤ EVPI [S3, high]. The net value subtracts the cost of obtaining Y, including the expected loss from its latency. [authoring judgment]

## 16. Parameters and ranges
Not warranted: value of information is specific to each decision model, prior and utility, so no general numerical ranges apply.

## 17. Computational realization
A `ValueOfInformation` quality computed for a candidate information source against a pending decision. RT05 computes or reads it when deciding whether to act now or wait; the result feeds the choice between acquiring evidence and acting, and RT12 records it. The runtime refuses to compute it without a declared decision and utility or loss, includes latency cost when the decision horizon is short, and returns UNKNOWN when the result model is missing (A12). A hypothesis can be marked decision-irrelevant for A11 only when no possible test result about it would change the action. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names value of information in its source basis or takes it directly as an argument.

## 19. Executable check
`voi(source, decision, model)` returns an expected value with unit and uncertainty. It refuses to compute without a declared decision, action set and utility or loss; refuses to report a negative expected value for costless information (that signals a model error); refuses a positive value when no declared result of the source would change the chosen action, however much uncertainty it removes; and refuses to rank a test above acting now without including its latency cost when the decision horizon is declared.

## 20. Falsifier
If, for a calibrated decision model, acquiring information with high computed value of information did not change actions or improve outcomes across repeated decisions, the computed value would be wrong for that setting.

## 21. Competency questions
- Could any result of this test change what we do now?
- Does the expected value of the information exceed its cost, including delay?
- Which hypotheses are decision-irrelevant because no feasible test result would change the action?

## 22. Axiom bindings
- A11 Differential preservation: a hypothesis may be set aside as decision-irrelevant only when no information about it would change the action, which is what value of information measures.
- A12 Uncertainty explicitness: unknown result models or priors are reported, not replaced by defaults.
- A39 Model-error allowance: value of information depends on the decision model and must allow for its inadequacy.

## 23. Source register
- S1: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock and abdominal trauma chapters (chapter/page not verified); verified 2026-12-18.
- S2: Pauker SG and Kassirer JP, 1980, The threshold approach to clinical decision making, New England Journal of Medicine 302(20):1109 to 1117.
- S3: Raiffa H and Schlaifer R, Applied Statistical Decision Theory, 1961, Division of Research, Graduate School of Business Administration, Harvard University, Boston (page not verified; 1961 date confirmed through contemporary reviews in Technometrics 3(3), 1961, doi:10.2307/1266736, and Econometrica 30(3), 1962, doi:10.2307/1909900; publisher not separately web-checked); verified 2026-12-18.
- S4: Howard RA, 1966, Information value theory, IEEE Transactions on Systems Science and Cybernetics SSC-2(1):22 to 26.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): the definition covers both expected and realized value; realized value can be negative after the fact while expected value of costless information cannot be, so profiles must declare which they hold. There is no relation from value of information to the diagnostic test or observation act it is a quality of; that tie is an attribute. BCSOR:089 has utility is defined from an outcome or option, and its use here treats "acquire this information" as an option. RC-3.0 C074 separated this class from Information gain BCSO:0131 in M08: information gain is now an uncertainty measure over a decision-relevant partition, independent of decision quality, and this definition states that value does not follow from uncertainty reduction alone, so the boundary is in the release rather than left to the reader.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
