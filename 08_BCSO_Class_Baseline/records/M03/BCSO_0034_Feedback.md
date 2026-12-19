---
id: BCSO:0034
label: Feedback
module: M03
parent: Information flow
constraints: A05
predicates: none
links:
  - BCSOR:014 BCSO:0031 | feeds back to: feedback returns response information to the controller
  - BCSOR:071 BCSO:0227 | has latency: feedback is delayed
  - BCSOR:026 BCSO:0029 | mediated by: feedback is carried by sensors
---
# BCSO:0034 Feedback

## 1. Identity
ID BCSO:0034, label Feedback, module M03 Regulation & Control, RC-3.0 parent Information flow.
RC-3.0 definition: "Information about system response returned to a controller or decision process and capable of modifying subsequent action."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information flow from response back to controller. Parent fits. [authoring judgment]

## 3. Scope and distinctions
- Negative feedback BCSO:0035 and Positive feedback BCSO:0036: subtypes by sign of effect.
- Feedforward control BCSO:0037: acts on predicted disturbance, not on returned response.
- Connection BCSO:0007: the path; feedback is the information travelling on it.

## 4. Necessary conditions
- Information about system response.
- Returned to a controller or decision process.
- Capable of modifying later action.

## 5. Required attributes
- `source_variable`, `sensor_ref`, `controller_ref`, `latency`, `sign` (if known).

## 6. Connections
- is_a Information flow (release parent, upper level).
- feeds back to (BCSOR:014) BCSO:0031 Controller: baroreceptor firing returns to the medulla.
- has latency (BCSOR:071) BCSO:0227 Latency: under a second for the baroreflex, hours for lab results.
- mediated by (BCSOR:026) BCSO:0029 Sensor: baroreceptors and bedside monitors.

## 7. Domain profile bindings
Not warranted: Feedback is a neutral control concept with no clinical code.

## 8. Physiological exemplar
Baroreflex feedback: a fall in arterial pressure reduces baroreceptor firing, which the medulla reads as a call for more sympathetic outflow; the resulting pressure rise restores firing [S1, high].

## 9. Failure and pathophysiology
Long feedback delays destabilize control. Mayer waves, arterial pressure oscillations near 0.1 Hz in humans, are attributed to delay in the sympathetic baroreflex loop [S2, moderate].

## 10. Observables and measurement
Feedback presence is shown by the response to a controlled perturbation (for example the heart rate change per mmHg during a phenylephrine or nitroprusside challenge, the baroreflex sensitivity) [S3, moderate].

## 11. Temporal behaviour
Each feedback path has a delay: neural baroreflex about 0.5 to 2 seconds, hormonal minutes, clinical lab feedback 20 minutes to hours. [authoring judgment]

## 12. Clinical reasoning use
In resuscitation, the team's feedback loop runs through measurements. Slow feedback (a lactate every two hours) means acting before confirmation, so the decision rule must allow for delay. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: feedback is information flow and is not itself a drug target; drugs act on sensors, controllers or effectors in the loop, recorded with those classes.

## 14. Non-biological realization
Frequency measurement returned to automatic generation control; identity/reuse. [authoring judgment]

## 15. Mathematical representation
The path y → C in a closed loop; loop transfer L(s) = C(s)P(s)H(s), with H the feedback (sensor) path including delay e^(−sT) [S4, high].

## 16. Parameters and ranges
- frequency of Mayer waves in humans | f_Mayer | about 0.1 | Hz | [S2, moderate]
- baroreflex sensitivity (heart rate) in healthy adults | BRS | about 5 to 15 | ms per mmHg | [S3, moderate]

## 17. Computational realization
A `FeedbackEdge` from a monitored variable to a controller with latency. RT11 collects responses and returns them to RT08 for replanning; RT05 refuses to treat an action as effective until feedback has arrived (A05). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Feedback; P017 ReassessmentRequired is triggered by response information that feedback carries.

## 19. Executable check
`declare_feedback(variable, sensor, controller, latency)` refuses a feedback path with no controller, no sensor or no latency.

## 20. Falsifier
Open the loop (block the sensor). If the controller's actions do not change in response to later perturbations, the feedback path was not active.

## 21. Competency questions
- How long until we learn whether this action worked?
- Is the loop closed, or is the controller acting blind?

## 22. Axiom bindings
- A05 Action is not success: only feedback shows whether action worked.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; nervous regulation of the circulation (chapter/page not verified); verified 2026-12-18.
- S2: Julien C, 2006, The enigma of Mayer waves: facts and models, Cardiovascular Research 70(1).
- S3: La Rovere MT, Pinna GD and Raczak G, 2008, Baroreflex sensitivity: measurement and clinical implications, Annals of Noninvasive Electrocardiology 13(2).
- S4: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
The release definition requires feedback to be "capable of modifying" action, which is hard to verify for implicit physiological loops.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
