---
id: BCSO:0284
label: Fragility
module: M18
parent: System quality
constraints: A08, A53, A56
predicates: none
links:
  - BCSOR:019 BCSO:0061 | perturbed by: fragility is stated against a named class and size of perturbation
  - BCSOR:027 BCSO:0050 | moderated by: as reserve is used up, the same small perturbation causes a larger loss
  - BCSOR:025 BCSO:0091 | contributes to: a fragile system lets a small local failure propagate into a cascade
  - BCSOR:064 BCSO:0044 | maps to: fragility to a perturbation class is the lack of robustness to that class
---
# BCSO:0284 Fragility

## 1. Identity
ID BCSO:0284, label Fragility, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent System quality.
RC-3.0 definition: "Propensity for small or localized perturbations to produce disproportionate loss of function, stability, or safety under specified conditions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A dispositional quality of a system under specified conditions: a property of its response curve to perturbation, realized only when a perturbation occurs. Parent System quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a system, a perturbation class and size, the conditions, and the disproportion: loss of function per unit perturbation compared with a reference state. A patient in late compensated haemorrhage who collapses after a dose of induction agent that a healthy patient tolerates is fragile to that perturbation.
- Robustness BCSO:0044: maintenance of function under a perturbation class; fragility is its lack for a specified class. A system can be robust to one class and fragile to another.
- Tipping point BCSO:0285: a boundary at which dynamics change qualitatively; a system near a tipping point is fragile, but fragility is a graded propensity, not a boundary.
- Tolerance BCSO:0076: how much perturbation can be borne; fragility describes disproportion of response.
- Safety margin BCSO:0060: distance to an unsafe boundary; small margin is one cause of fragility.

## 4. Necessary conditions
- A named perturbation class and size. "Fragile" with no perturbation is undefined.
- A disproportion: loss of function per unit perturbation greater than in a declared reference state.
- Specified conditions under which the propensity holds.

## 5. Required attributes
- `system_ref`, `perturbation_class`, `perturbation_size` with unit, `response_measure`, `reference_state`, `disproportion` (ratio or curvature), `conditions`, `scale` (A53), `time`.

## 6. Connections
- is_a System quality (release parent).
- perturbed by (BCSOR:019) BCSO:0061 Perturbation: the induction dose, the further 200 mL bleed, the change of position.
- moderated by (BCSOR:027) BCSO:0050 Reserve capacity: at low reserve the pressure-volume response steepens, so small losses cause large falls.
- contributes to (BCSOR:025) BCSO:0091 Cascade: hypotension leads to hypoperfusion, acidosis and further cardiovascular depression.
- maps to (BCSOR:064) BCSO:0044 Robustness: the two describe the same response curve from opposite sides for a given perturbation class.
- Incoming: Robustness BCSO:0044 maps to it; Topology BCSO:0009 contributes to it.

## 7. Domain profile bindings
Not warranted: fragility is a neutral systems quality; clinical frailty scales measure a different construct and are not a clean match.

## 8. Physiological exemplar
As haemorrhage progresses, compensation keeps pressure near normal through class II, but as losses exceed about 30 percent the pressure becomes highly sensitive to further loss, and a small extra bleed or loss of sympathetic tone can cause abrupt hypotension [S1, high] [S2, moderate]. Induction of anaesthesia for intubation removes sympathetic tone and switches to positive-pressure ventilation, and in shocked patients peri-intubation hypotension and cardiac arrest are well-recognized [S3, moderate].

## 9. Failure and pathophysiology
Fragility arises when compensation is near its ceiling, reserve is low, or the system sits near a tipping point; the response to perturbation becomes convex (each extra unit of perturbation does more harm than the last) [S4, moderate]. Highly optimized systems can be robust to expected perturbations and fragile to rare ones, the "robust yet fragile" pattern [S5, moderate]. The reasoning failure is to judge fragility from current output alone: a normal pressure says nothing about the slope of the response (A08).

## 10. Observables and measurement
Fragility is estimated from the response to a small, safe probe (for example, the pressure response to a passive leg raise or a small fluid bolus) or from early-warning signs near a tipping point such as rising variance and slowed recovery [S6, moderate] [authoring judgment]. Shock index rises as compensation is strained and is used as a bedside marker of haemodynamic vulnerability [S7, moderate].

## 11. Temporal behaviour
Fragility increases as reserve is consumed and compensation saturates, often over minutes in active haemorrhage, and can fall again after resuscitation restores reserve [S1, high] [authoring judgment].

## 12. Clinical reasoning use
Question: how badly will this patient respond to the next small insult, including the one we are about to cause? Ignoring fragility leads to intubating a compensating haemorrhage patient without resuscitation first, or moving a fragile patient for imaging before control of bleeding [S3, moderate].

## 13. Intervention and pharmacological evidence
In shocked patients requiring intubation, resuscitation before induction, reduced induction doses and having vasopressors ready are recommended to limit peri-intubation collapse [Evidence: expert consensus] [S3, moderate].

## 14. Non-biological realization
A tightly coupled power grid near capacity, in which one line trip triggers cascading outages [S8, moderate]. Mapping kind: structural; TM0.

## 15. Mathematical representation
For response loss L(p) to perturbation size p in state z, fragility over [0, p₀] is the convexity of harm: F = L(p₀) − 2 L(p₀/2) + L(0) > 0, or locally ∂²L/∂p² > 0, compared with a reference state [S4, moderate]. A simpler local measure is the gain ∂L/∂p relative to its value in the reference state. [authoring judgment]

## 16. Parameters and ranges
- blood volume loss above which hypotension is typical (ATLS class III) | L_III | above 30 | percent of blood volume | [S1, high]
- shock index associated with increased transfusion need | SI_thr | about 0.9 to 1.0 or above | dimensionless | [S7, moderate]

## 17. Computational realization
A `Fragility` assessment `{system_ref, perturbation_class, response_gain, convexity, reference_state, conditions}` produced from response models or probe data. RT09 (assurance kernel) raises the evidence and authority threshold for an action whose expected perturbation is large relative to estimated fragility (A36). RT08 (planner) prefers sequences that restore reserve before a perturbing action. RT05 (semantic validator) refuses a fragility statement with no perturbation class. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Fragility in its release source; it informs the Safety term of P007 and the Robustness term of P009 indirectly.

## 19. Executable check
`fragility(system, perturbation_class)` refuses a claim with no perturbation class or reference state, refuses to infer low fragility from normal current output alone, and returns UNKNOWN when no response model or probe data exist.

## 20. Falsifier
If patients judged fragile by the record's criteria showed no greater loss of function after a standard small perturbation than patients judged not fragile, the assessment does not capture fragility.

## 21. Competency questions
- To which perturbations is this patient fragile now, compared with a well-compensated state?
- Will the planned procedure itself be a disproportionate perturbation?
- What would reduce fragility before acting?

## 22. Axiom bindings
- A08 Health beyond output: normal output does not establish low fragility.
- A53 Scale binding: fragility is stated at the scale of the function lost.
- A56 Regime awareness: fragility near a tipping point is not assumed to be reversible along the same path.

## 23. Source register
- S1: American College of Surgeons, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, shock chapter, classes of haemorrhage; chapter/page not verified; verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: Higgs A et al., 2018, Guidelines for the management of tracheal intubation in critically ill adults, British Journal of Anaesthesia 120(2):323 to 352.
- S4: Taleb NN and Douady R, 2013, Mathematical definition, mapping, and detection of (anti)fragility, Quantitative Finance 13(11):1677 to 1689.
- S5: Csete ME and Doyle JC, 2002, Reverse engineering of biological complexity, Science 295(5560):1664 to 1669.
- S6: Scheffer M et al., 2009, Early-warning signals for critical transitions, Nature 461:53 to 59.
- S7: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S8: Buldyrev SV et al., 2010, Catastrophic cascade of failures in interdependent networks, Nature 464:1025 to 1028.

## 24. Known gaps and limitations
"Small", "localized" and "disproportionate" have no reference in the release definition; a profile must declare the reference state and the disproportion measure. Constraint A36 is used in field 17 for the action threshold but is not bound in front matter because the class itself is not an intervention. The RC-2.2 core, carried into RC-3.0 has no inverse relation for Robustness; maps to is used.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
