---
id: BCSO:0137
label: Diagnostic intervention
module: M09
parent: Intervention
constraints: A10, A11, A41
predicates: none
links:
  - BCSOR:035 BCSO:0115 | discriminates among: a diagnostic intervention is chosen to separate competing hypotheses
  - BCSOR:034 BCSO:0113 | updates belief in: its result revises belief in the hypotheses
  - BCSOR:040 BCSO:0275 | justified by: its justification is the expected value of the information it yields
  - BCSOR:075 BCSO:0120 | has result: the action yields a diagnostic result
  - BCSOR:098 BCSO:0288 | has hazard: probes can harm, such as fluid overload from a fluid challenge
---
# BCSO:0137 Diagnostic intervention

## 1. Identity
ID BCSO:0137, label Diagnostic intervention, module M09 Intervention & Treatment Logic, frozen parent Intervention (BCSO:0133).
Frozen definition: "An action undertaken primarily to generate discriminating evidence, including controlled probes or tests."
Development record. RC-2.2 frozen definition controls.

## 2. Ontological category
A process, an intervention whose primary product is information. Parent Intervention fits; the frozen definition says "action" rather than "intervention", but the parent makes it one. [authoring judgment]

## 3. Scope and distinctions
An instance is an action taken primarily to generate evidence: a FAST scan for intraperitoneal blood, a passive leg raise to test preload responsiveness, a 250 to 500 mL fluid challenge read as a probe, a trial of a drug whose response discriminates between causes.
- Diagnostic test BCSO:0119: a planned measurement process. A diagnostic intervention may include a test, but the class covers actions that change the system to see how it responds (controlled probes), which passive tests do not.
- Observation act BCSO:0236: observes without intending to change the system. A passive leg raise changes preload; a blood pressure reading does not.
- Diagnostic result BCSO:0120: the information the intervention produces.
- Therapeutic interventions also produce information (response to transfusion). The test is primary intent.

## 4. Necessary conditions
- Primary intent is to generate discriminating evidence.
- At least two hypotheses whose predictions differ for the outcome of the action. Without discrimination the action is not diagnostic.
- A defined reading of the result.

## 5. Required attributes
- `question_ref` (BCSO:0118), `hypotheses_discriminated[]`, `predicted_result_per_hypothesis`, `procedure`, `result_ref`, `expected_information_gain` or value of information, `hazards`, plus the Intervention attributes.

## 6. Connections
- is_a BCSO:0133 Intervention (frozen parent).
- discriminates among (BCSOR:035) BCSO:0115 Differential set: preload-responsive hypovolaemia against cardiogenic or obstructive causes.
- updates belief in (BCSOR:034) BCSO:0113 Hypothesis: a positive FAST raises belief in intra-abdominal haemorrhage.
- justified by (BCSOR:040) BCSO:0275 Value of information: worth doing only if the result could change the decision.
- has result (BCSOR:075) BCSO:0120 Diagnostic result: the scan finding or the change in aortic flow.
- has hazard (BCSOR:098) BCSO:0288 Hazard: a fluid challenge in a non-responder adds volume without benefit.

## 7. Domain profile bindings
Not warranted: diagnostic intent is a neutral classification, and specific diagnostic procedures are coded individually in clinical profiles.

## 8. Physiological exemplar
A passive leg raise shifts about 300 mL of venous blood toward the heart, a reversible endogenous fluid challenge; an increase in aortic blood flow of about 10 percent or more predicted fluid responsiveness in critically ill patients [S1, moderate]. In trauma, FAST examination detects intraperitoneal fluid in the unstable patient and directs them to laparotomy [S2, high]. ATLS reads the response to an initial fluid bolus (rapid, transient or no response) as evidence about ongoing bleeding [S2, high].

## 9. Failure and pathophysiology
Diagnostic interventions fail when the result does not discriminate (FAST misses retroperitoneal bleeding), when the probe harms, or when the result is read without its procedure (a leg raise judged by blood pressure rather than flow is less accurate) [S1, moderate] [S2, high]. The reasoning failure is to order a probe whose result could not change the decision. [authoring judgment]

## 10. Observables and measurement
The observable is the result relative to a predicted pattern: change in aortic flow or stroke volume (percent), free fluid present or absent on FAST, blood pressure response category after a bolus [S1, moderate] [S2, high].

## 11. Temporal behaviour
Probes have a defined reading window: the leg raise effect peaks within about a minute and is reversible [S1, moderate]. The response to a bolus is read over minutes [S2, high].

## 12. Clinical reasoning use
Question: which action would most change what we believe and do next? The error from ignoring the class is treating a probe as therapy (giving repeated boluses without reading the response) or therapy as a probe without declaring it. [authoring judgment]

## 13. Intervention and pharmacological evidence
Passive leg raising predicts fluid responsiveness when read by flow measurement [Evidence: observational] [S1, moderate]. FAST is recommended in the primary survey of unstable trauma patients [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A canary deployment or a fault-injection test that perturbs a system to discriminate between failure hypotheses. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Expected information gain EIG(a) = H(Θ) − E_r[H(Θ | r, a)] over hypotheses Θ; value of information VOI(a) = E_r[max_d EU(d | r)] − max_d EU(d) − cost(a), the latter including harm. The action is worthwhile if VOI(a) > 0. [S3, moderate]

## 16. Parameters and ranges
- aortic flow increase on passive leg raise predicting fluid responsiveness | ΔABF | about 10 or more | percent | [S1, moderate]

## 17. Computational realization
A `DiagnosticIntervention` linked to a differential and a predicted-result table. RT08 (planner) ranks candidate probes by value of information; RT09 (assurance kernel) gates probes that carry harm; RT07 adapters return results as evidence; RT05 (semantic validator) refuses a result with no procedure attached (A41, A44). [authoring judgment]

## 18. Predicate roles
No frozen predicate names Diagnostic intervention. Its results feed P006 EvidenceSufficient and, when they contradict the working hypothesis, P017 ReassessmentRequired [S4, high]. As an intervention it is the action argument of P007 ActionAdmissible [S4, high].

## 19. Executable check
`validate_diagnostic(a)` refuses an instance with no hypotheses it discriminates among, refuses one whose predicted results are identical across hypotheses, and refuses a result record without the procedure that produced it.

## 20. Falsifier
If the declared hypotheses predicted the same result distribution for the action, or the result left belief unchanged across cases, the action was not diagnostic for that differential.

## 21. Competency questions
- Which hypotheses does this action separate, and what result does each predict?
- Could the result change what we do next?
- What harm does the probe carry?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the result is evidence, kept separate from the hypotheses it bears on.
- A11 Differential preservation: the action is defined against a maintained differential.
- A41 Observation act/result separation: the diagnostic action and its result are distinct objects.

## 23. Source register
- S1: Monnet X et al., 2006, Passive leg raising predicts fluid responsiveness in the critically ill, Critical Care Medicine 34(5):1402 to 1407.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago: American College of Surgeons, chapter 1 Initial Assessment and Management (pp. 2 to 21) and chapter 3 Shock (pp. 42 to 61); specific page not verified; verified 2026-12-18.
- S3: Raiffa H and Schlaifer R, 1961, Applied Statistical Decision Theory, Boston: Division of Research, Graduate School of Business Administration, Harvard University; chapter/page not verified; verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P006, P007, P017.

## 24. Known gaps and limitations
The frozen definition uses "action" rather than "intervention" and includes "tests", which overlaps with Diagnostic test BCSO:0119 (parent Planned process, outside this module). The record separates them by whether the system is deliberately changed, which is authoring judgment. BCSOR:075 has result is typed for observation acts; using it from an intervention is a stretch the frozen relation set forces.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
