---
id: BCSO:0152
label: Therapeutic window
module: M09
parent: Information content entity
constraints: A21, A31, A43, A45
predicates: none
links:
  - BCSOR:077 BCSO:0240 | has quantity kind: the window is a range of a declared quantity (dose, exposure, achieved target)
  - BCSOR:079 BCSO:0242 | has unit: its bounds carry units
  - BCSOR:068 BCSO:0209 | valid in domain profile: a window holds for a declared population and setting
  - BCSOR:066 BCSO:0213 | has boundary condition: conditions such as brain injury shift or replace the window
  - BCSOR:032 BCSO:0104 | has uncertainty: both bounds are estimates with uncertainty
---
# BCSO:0152 Therapeutic window

## 1. Identity
ID BCSO:0152, label Therapeutic window, module M09 Intervention & Treatment Logic, RC-3.0 parent Information content entity.
RC-3.0 definition: "Range of intervention intensity or exposure within which expected benefit is acceptable relative to harm or instability."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared range with a lower bound (below which benefit is inadequate) and an upper bound (above which harm or instability is unacceptable). Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a range of intensity or exposure for one intervention in a declared population: resuscitation to a systolic pressure of about 80 to 90 mmHg in bleeding trauma without brain injury; a target plasma concentration range for a drug with a narrow margin, such as an anti-Xa range for heparin.
- Target range BCSO:0019: the desired range of a regulated variable of the system. A therapeutic window is about the intervention's intensity or exposure, though it may be expressed through the achieved variable (as with the pressure target).
- Dose or intensity BCSO:0141: a specific value; the window is the admissible range.
- Safety margin BCSO:0060: distance from current state to an unsafe boundary. The window's upper bound is one such boundary for the intervention.
- Contraindication BCSO:0145: a condition that blocks use; the window bounds intensity when use is allowed.
- Time windows (tranexamic acid within 3 hours) are preconditions (BCSO:0144), not therapeutic windows in this definition's sense of intensity or exposure.

## 4. Necessary conditions
- A lower and an upper bound on intensity or exposure (either may be open, but at least one is declared).
- Tied to one intervention and one declared population or profile.
- Each bound justified by benefit or by harm or instability.

## 5. Required attributes
- `intervention_ref`, `quantity` (dose, rate, concentration, achieved variable), `lower_bound` with basis, `upper_bound` with basis, `unit`, `population_profile_ref`, `boundary_conditions[]`, `uncertainty`, `source` with version.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: pressure for the resuscitation target.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: mmHg.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: adult trauma with haemorrhage and no brain injury.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: severe brain injury replaces the window with a higher pressure target.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the bounds rest on limited trial data and vary by mechanism of injury.
- Incoming: Dose or intensity BCSO:0141 is constrained by it.

## 7. Domain profile bindings
Not warranted: windows are values attached to specific interventions in drug and guideline knowledge bases, and the neutral class has no single code.

## 8. Physiological exemplar
In bleeding trauma without brain injury, guidelines recommend a target systolic pressure of about 80 to 90 mmHg until major bleeding is stopped [S1, moderate]. The lower bound protects organ perfusion; the upper bound limits further bleeding and dilution from aggressive fluid, supported by improved survival with delayed resuscitation in penetrating torso injury [S2, moderate]. In severe traumatic brain injury the window is replaced by a mean arterial pressure of 80 mmHg or more [S1, moderate].

## 9. Failure and pathophysiology
Below the window, the intervention fails to protect the target (hypoperfusion); above it, harm or instability (rebleeding, dilutional coagulopathy) [S1, moderate] [S2, moderate]. A reasoning failure is to apply a window outside its population (permissive hypotension in head injury or in prolonged evacuation times). The width is pharmacological: drugs with a narrow ratio between toxic and effective exposure need monitoring [S3, high].

## 10. Observables and measurement
The window is checked against the observable it is expressed in: achieved systolic or mean pressure (mmHg), drug concentration, or delivered dose [S1, moderate] [S3, high].

## 11. Temporal behaviour
Windows can change during an episode: the permissive range applies until haemorrhage is controlled, after which normal targets resume [S1, moderate]. Tolerance or changing clearance can move a drug's window over days.

## 12. Clinical reasoning use
Question: how much is enough and how much is too much, for this patient in this condition? The error from ignoring the class is maximizing a variable that should be held in a range (pushing pressure to normal in uncontrolled bleeding). [authoring judgment]

## 13. Intervention and pharmacological evidence
Target systolic pressure of about 80 to 90 mmHg until major bleeding is stopped, without brain injury [Evidence: guideline] [S1, moderate]. Delayed versus immediate fluid resuscitation in hypotensive penetrating torso injury improved survival [Evidence: RCT] [S2, moderate].

## 14. Non-biological realization
An autoscaler's operating band: too few instances causes latency, too many causes cost and contention; or a learning-rate range in model training. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
W = [q_min, q_max] on quantity q with unit u, where q_min = inf{q : E[benefit | q] ≥ B_min} and q_max = sup{q : P(harm or instability | q) ≤ H_tol}, both evaluated in a declared population. The classic pharmacological summary is the therapeutic index TD50/ED50 [S3, high].

## 16. Parameters and ranges
- target systolic pressure, bleeding trauma without brain injury | SBP_window | about 80 to 90 | mmHg | [S1, moderate]
- target mean arterial pressure, severe brain injury with bleeding | MAP_TBI | 80 or more | mmHg | [S1, moderate]

## 17. Computational realization
A `Window` attached to an intervention and a profile. RT04 (type and unit checker) refuses comparisons in incompatible units (A43); RT09 (assurance kernel) refuses a dose or target outside the window without authorized justification and refuses to apply a window to a patient outside its profile; RT11 (monitor) watches the achieved quantity and both bounds concurrently (A21). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes the therapeutic window as an argument; it enters P007 ActionAdmissible only through the Safety term.

## 19. Executable check
`check_window(w, dose_or_value, patient)` refuses a window with no unit or no declared population, refuses to apply a window when the patient matches a declared boundary condition (for example severe brain injury), and refuses a value outside the window without a recorded justification.

## 20. Falsifier
If outcomes were no better for patients kept inside the declared window than for comparable patients kept above or below it, the window's bounds would be wrong.

## 21. Competency questions
- What range of intensity is acceptable for this intervention in this patient?
- Does any boundary condition replace the window?
- Is the achieved value inside the window now?

## 22. Axiom bindings
- A21 Adverse response monitoring: the upper bound is monitored for harm while the lower is monitored for benefit.
- A31 Boundary-condition obligation: windows declare the conditions under which they hold.
- A43 Unit compatibility: comparing a dose or value with the window requires compatible units.
- A45 Reference contextuality: a window names the population and setting it applies to.

## 23. Source register
- S1: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S2: Bickell WH et al., 1994, Immediate versus delayed fluid resuscitation for hypotensive patients with penetrating torso injuries, New England Journal of Medicine 331(17):1105 to 1109.
- S3: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapter/page not verified; verified 2026-12-18.

## 24. Known gaps and limitations
The definition covers intensity or exposure but not time; time windows (tranexamic acid within 3 hours) are common clinical usage of "window" and are handled here as preconditions. The permissive pressure target is a window on an achieved variable rather than on a dose, which the definition admits only loosely. No relation links the window to Benefit BCSO:0269 and Harm BCSO:0270, which define its bounds.
Source check 2026-12-18: Rang and Dale's Pharmacology register entry corrected to the current 10th edition (2023), whose first author is Ritter JM, not Rang HP.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
