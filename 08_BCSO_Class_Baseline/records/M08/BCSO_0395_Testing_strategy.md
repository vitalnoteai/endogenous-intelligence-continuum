---
id: BCSO:0395
label: Testing strategy
module: M08
parent: Plan specification
constraints: A11, A19, A44, A51
predicates: none
links:
  - BCSOR:103 BCSO:0118 | is about: the diagnostic question the strategy answers
  - BCSOR:118 BCSO:0119 | has member: the diagnostic tests selected
  - BCSOR:118 BCSO:0476 | has member: the positivity rule for each test and for the combination
  - BCSOR:118 BCSO:0153 | has member: the stopping conditions
  - BCSOR:040 BCSO:0275 | justified by: the expected value of information of each test and of the sequence
  - BCSOR:112 BCSO:0383 | tests: the can't-miss hypotheses it must exclude, worst first
---
# BCSO:0395 Testing strategy

## 1. Identity
ID BCSO:0395, label Testing strategy, module M08 Diagnostic Reasoning, release parent Plan specification (RC-3.0 draft, Tier 2).
Definition: "A plan specification that selects diagnostic tests and fixes their sequence, combination (serial or parallel), positivity rules and stopping conditions for a diagnostic question."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A plan specification: a prescriptive information artifact that is realized by a sequence of diagnostic test acts. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the suspected pulmonary embolism pathway (clinical probability score, then D-dimer if "unlikely", CT pulmonary angiography if D-dimer is raised or if "likely"); in abdominal trauma, FAST first, then CT if haemodynamically stable or laparotomy if unstable with a positive FAST; serial confirmatory testing in HIV diagnosis.
- Diagnostic test BCSO:0119: one test; the strategy combines tests with rules.
- Testing in a case definition BCSO:0384: criteria for classification; a strategy is for answering a question in a case, with stopping.
- Intervention sequence BCSO:0143: an ordered set of interventions; a testing strategy is its diagnostic analogue with combination rules.
- Value of information BCSO:0275: justifies each step; not the plan.
- Screening (BCSO:0797, Tier 2): a test applied to a population; a screening programme contains a testing strategy.

## 4. Necessary conditions
- A diagnostic question.
- At least one selected test with a positivity rule.
- A sequence or combination rule and a stopping condition. A list of tests with no order or stopping is an order set, not a strategy.

## 5. Required attributes
- `question_ref`, `tests[]` (with version and positivity rule), `structure` (serial "all positive", parallel "any positive", conditional sequence), `entry_criteria`, `stopping_conditions`, `combined_se`, `combined_sp` with the independence assumption declared, `expected_cost`, `expected_harm` (radiation, contrast, invasive follow-up), `source` (guideline, version).

## 6. Connections
- is_a Plan specification (release parent).
- is about (BCSOR:103) BCSO:0118 Diagnostic question.
- has member (BCSOR:118) BCSO:0119 Diagnostic test.
- has member (BCSOR:118) BCSO:0476 Positivity criterion.
- has member (BCSOR:118) BCSO:0153 Stopping rule.
- justified by (BCSOR:040) BCSO:0275 Value of information.
- tests (BCSOR:112) BCSO:0383 Can't-miss hypothesis.

## 7. Domain profile bindings
Not warranted: testing strategies are published as guideline pathways identified by issuer and version, not by terminology codes; the individual tests carry LOINC or procedure codes.

## 8. Physiological exemplar
In abdominal trauma, ATLS uses FAST as a rapid first test; a haemodynamically unstable patient with a positive FAST goes to haemorrhage control, while a stable patient goes on to CT, which has higher sensitivity for solid-organ injury [S1, high]. In suspected pulmonary embolism, a strategy of a dichotomized Wells score followed by D-dimer, with CT only when D-dimer is raised or the score says "likely", left a 3-month venous thromboembolism rate of about 0.5 percent in patients managed without imaging [S2, moderate]. For two tests with conditionally independent results, serial testing ("both positive") raises specificity and lowers sensitivity; parallel testing ("either positive") does the reverse [S3, high].

## 9. Failure and pathophysiology
Strategies fail when tests are conditionally dependent (two tests that both miss early bleeding), so combined accuracy is worse than the independence formula predicts; when stopping rules are absent, causing cascades and incidental findings; when the first test's spectrum differs from the strategy's derivation population (D-dimer is less specific in older and hospitalized patients) [S2, moderate] [S3, high]. [authoring judgment]

## 10. Observables and measurement
Combined sensitivity and specificity of the strategy against a reference standard and follow-up, failure rate (missed cases at follow-up), yield per test, imaging rate, time to diagnosis and cost [S2, moderate] [S3, high].

## 11. Temporal behaviour
Sequential strategies trade time for fewer tests; parallel strategies trade cost and false positives for speed. In unstable patients, parallel or abbreviated strategies are used because delay is harmful. [authoring judgment]

## 12. Clinical reasoning use
Question: which tests, in what order, combined how, and when do I stop? It is how the threshold model and information gain become a concrete plan. The error from ignoring it is test-by-test ordering without a stopping rule, or reading a combination as if its accuracy were the best single test's [S3, high].

## 13. Intervention and pharmacological evidence
Validated pathways (for example probability score plus D-dimer before CT in suspected pulmonary embolism) are guideline practice and were evaluated in management outcome studies [Evidence: observational] [S2, moderate]. Anticoagulation changes D-dimer, so strategies require the drug history [Evidence: mechanistic] [authoring judgment].

## 14. Non-biological realization
An active-learning or sequential probing policy for fault isolation: an ordered tool-call plan (check health endpoint, then logs, then a canary) with positivity rules and a stopping condition. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Under conditional independence, serial (both positive): Se = Se_1·Se_2, Sp = 1 − (1 − Sp_1)(1 − Sp_2); parallel (either positive): Se = 1 − (1 − Se_1)(1 − Se_2), Sp = Sp_1·Sp_2 [S3, high]. A sequential strategy is a decision tree; the optimal next test maximizes expected value of information minus cost, and testing stops when the posterior leaves the band between test and treatment thresholds. [authoring judgment]

## 16. Parameters and ranges
- serial combination sensitivity, conditional independence | Se_serial | Se_1 × Se_2 | proportion | [S3, high]
- parallel combination sensitivity, conditional independence | Se_parallel | 1 − (1 − Se_1)(1 − Se_2) | proportion | [S3, high]
- 3-month VTE rate after PE unlikely plus normal D-dimer, no imaging | r_VTE_3m | about 0.005 | proportion | [S2, moderate]

## 17. Computational realization
A `TestingStrategy` decision tree in RT03 (ontology and profile resolver), versioned by guideline. RT08 (planner) executes it step by step, choosing the next test by the tree or by value of information; RT05 (semantic validator) checks entry criteria and refuses steps whose preconditions are not met; RT11 (monitor) applies stopping conditions. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0395 in its source basis; the strategy plans tests whose results enter predicates individually.

## 19. Executable check
`validate_testing_strategy(s)` requires question, tests with positivity rules, structure and stopping conditions. It refuses a strategy without a stopping condition, refuses combined accuracy computed by the independence formula when tests are declared dependent, and refuses entry of a patient outside the strategy's entry criteria (for example D-dimer-only exclusion when probability is "likely").

## 20. Falsifier
If combined sensitivity and specificity measured for serial and parallel strategies did not move in the directions predicted by the combination rules, beyond what conditional dependence explains, the representation in field 15 would be wrong.

## 21. Competency questions
- For this question, which tests in which order, combined how, and with what stopping rule?
- What are the strategy's combined sensitivity and specificity, under which dependence assumption?
- Which can't-miss hypotheses does it exclude, and with what residual failure rate?

## 22. Axiom bindings
- A11 Differential preservation: the strategy keeps hypotheses open until its stopping rule excludes them.
- A19 Sequence semantics: the order is a dependency structure, not narrative.
- A44 Procedure dependence: each test's procedure and cut-off are part of the strategy.
- A51 Decision objective explicitness: the strategy states what it trades (missed cases, imaging, cost).

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons; abdominal and pelvic trauma chapter; edition and page to confirm.
- S2: van Belle A et al. (Christopher Study Investigators), 2006, Effectiveness of managing suspected pulmonary embolism using an algorithm combining clinical probability, D-dimer testing, and computed tomography, JAMA 295(2):172 to 179; figures to confirm.
- S3: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell; chapters on multiple tests; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition does not mention conditional dependence between tests, which is the main reason combined accuracy departs from the textbook formulas; the record requires the assumption to be declared. Tests BCSOR:112 to Can't-miss hypothesis BCSO:0383 is a class-level reading (strategies for a question name the hypotheses they exclude). Two of the field 16 rows are form rows (formulas), not numeric.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
