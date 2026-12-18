---
id: BCSO:0440
label: Support dependence
module: M10
parent: BCSO:0016
constraints: A02, A07, A23, A36
predicates: none
links:
  - BCSOR:026 BCSO:0136 | mediated by: viability or function is held through the ongoing supportive intervention
  - BCSOR:026 BCSO:0403 | mediated by: in full dependence an external system substitutes for the host function
  - BCSOR:024 BCSO:0074 | causes: withdrawal of support from a dependent state causes decompensation, under the dependence model
  - BCSOR:018 BCSO:0020 | constrained by: without support the state lies outside the viability envelope
  - BCSOR:038 BCSO:0128 | has prognosis: prolonged dependence carries its own prognosis, worse with longer duration
---
# BCSO:0440 Support dependence

## 1. Identity
ID BCSO:0440, label Support dependence, module M10 Response, Recovery & Prevention, parent BCSO:0016 System state.
Definition: "A state in which viability or function depends on ongoing external intervention such that withdrawal causes decompensation."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A system state, time-indexed and defined by a counterfactual about withdrawal. Parent BCSO:0016 System state fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the supported function, the support, its intensity, the interval and the evidence for dependence (failed withdrawal trial, or physiology that makes a trial unsafe). Mechanical ventilation after failed spontaneous breathing trials; vasopressor dependence in shock; dialysis dependence after acute kidney injury; adrenal suppression on long-term glucocorticoids [S1, high] [S2, high].
- Controlled state BCSO:0439: withdrawal returns a variable out of range; dependence requires that withdrawal causes decompensation.
- Physical dependence BCSO:0335: neuroadaptation producing a withdrawal syndrome; that is dependence created by the agent, whereas support dependence is dependence on the function the support supplies. Adrenal suppression sits between the two.
- Function substitution BCSO:0403: the support itself; dependence is the state of the host.
- Compensated state (P002): external support is not compensation unless the profile says so.

## 4. Necessary conditions
- An ongoing external intervention supplying or supporting a function.
- Evidence that withdrawal would cause decompensation (a failed trial, or a declared unsafe-to-trial state).
- A time index; dependence is reassessed, not permanent by assertion.

## 5. Required attributes
- `function_ref`, `support_ref` with intensity (ventilator settings, vasopressor dose, dialysis schedule), `interval` (A02), `evidence` (failed trials with dates, or unsafe-to-trial rationale), `duration_category` (for ventilation: simple, difficult, prolonged weaning), `reversibility` expectation.

## 6. Connections
- is_a BCSO:0016 System state (parent).
- mediated by (BCSOR:026) BCSO:0136 Supportive intervention.
- mediated by (BCSOR:026) BCSO:0403 Function substitution: ventilation, dialysis, ECMO.
- causes (BCSOR:024) BCSO:0074 Decompensation: on withdrawal, asserted under the stated dependence model (A14 via the evidence attribute).
- constrained by (BCSOR:018) BCSO:0020 Viability envelope.
- has prognosis (BCSOR:038) BCSO:0128 Prognosis: patients in the prolonged weaning group have higher mortality than those weaned simply [S1, high].

## 7. Domain profile bindings
Not warranted: some profiles code ventilator or dialysis dependence as a status, but none carries the withdrawal-causes-decompensation test this class requires.

## 8. Physiological exemplar
A patient ventilated for septic shock fails spontaneous breathing trials on successive days; by the international weaning conference categories this is difficult weaning, and prolonged weaning once more than three trials or more than seven days from the first trial are needed [S1, high]. In shock, a patient whose MAP collapses each time noradrenaline is reduced is vasopressor-dependent; the dependence ends when the vasoplegia resolves, not when the dose is lowered [authoring judgment].

## 9. Failure and pathophysiology
Dependence is prolonged by the support itself: ventilator-induced diaphragm dysfunction, sedation, deconditioning [S1, high]; long-term glucocorticoids suppress the HPA axis, so abrupt withdrawal risks adrenal crisis [S2, high]. Reasoning failures: withdrawing support on a single good value; or never testing withdrawal, leaving a patient on support longer than needed [S1, high].

## 10. Observables and measurement
Withdrawal trials (spontaneous breathing trial, vasopressor down-titration, dialysis holiday with urine output and creatinine), their outcomes and the support intensity over time [S1, high] [S3, high].

## 11. Temporal behaviour
Dependence is reassessed daily in critical care; duration categories (simple, difficult, prolonged) mark trajectory [S1, high]. Recovery of a suppressed endocrine axis may take months [S2, high].

## 12. Clinical reasoning use
Question: does this patient still need the support, and what happens if it is removed? It drives daily weaning assessment and goals-of-care discussions when dependence becomes prolonged [S1, high].

## 13. Intervention and pharmacological evidence
Daily spontaneous breathing trials, paired with sedation interruption, shortened time on the ventilator compared with usual care [Evidence: RCT] [S4, high]. Glucocorticoids given long term are tapered to allow the suppressed axis to recover [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
A system that cannot run without a scaffold, guardrail or human in the loop: a model that fails without a retrieval layer, a service that crashes when a cache is removed. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Dependent(f, s, W) ⟺ ∀t ∈ W: Viable(Z_t | s on) ∧ P(Decompensated(Z_t, Z_{t+Δ}) | s withdrawn) ≥ θ, with Δ the withdrawal-response latency and θ a profile threshold; evidence for the second term is a failed trial or a declared unsafe-to-trial state [authoring judgment].

## 16. Parameters and ranges
- time from first spontaneous breathing trial defining prolonged weaning | T_prolonged | above 7 | days | [S1, high]
- failed weaning attempts defining prolonged weaning | N_SBT_prolonged | more than 3 | attempts | [S1, high]

## 17. Computational realization
A `SupportDependence` assertion: function, support, intensity, interval, evidence. RT11 opens a daily reassessment obligation (a weaning screen) while it holds; RT09 refuses withdrawal actions without a monitoring plan; RT05 treats function preserved by support as preserved by external means in P002 and P009. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. Under P002 Compensated, support is not compensation by default; under P009 Recovered, the state blocks recovery (A23). P001 Viable may be TRUE only conditional on the support. [authoring judgment]

## 19. Executable check
`support_dependence(function, window)` requires a support record and dependence evidence. It refuses a dependence assertion with no failed trial and no unsafe-to-trial rationale, refuses Recovered while dependence holds, and refuses a withdrawal action with no monitoring plan.

## 20. Falsifier
If patients classified as dependent tolerated withdrawal without decompensation at rates similar to those classified independent, the evidence rule for dependence would be wrong.

## 21. Competency questions
- What function is supported, and what is the evidence that withdrawal would fail?
- How long has dependence lasted, and in which weaning category?
- Should goals of care be revisited given prolonged dependence?

## 22. Axiom bindings
- A02 State-time binding: dependence is asserted over an interval and reassessed.
- A07 Compensation distinction: preserved output under support does not show recovery.
- A23 Recovery burden test: output preserved only by external support is not recovery.
- A36 Reversibility awareness: withdrawal of life support may be irreversible in effect, raising the evidence threshold.

## 23. Source register
- S1: Boles JM, Bion J, Connors A et al., 2007, Weaning from mechanical ventilation, European Respiratory Journal 29(5):1033 to 1056, doi:10.1183/09031936.00010206.
- S2: Melmed S, Auchus RJ, Goldfine AB, Koenig RJ and Rosen CJ (eds), 2020, Williams Textbook of Endocrinology, 14th edition, Elsevier; glucocorticoid-induced adrenal insufficiency; page to confirm.
- S3: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO clinical practice guideline for acute kidney injury, Kidney International Supplements 2(1):1 to 138.
- S4: Girard TD, Kress JP, Fuchs BD et al., 2008, Efficacy and safety of a paired sedation and ventilator weaning protocol for mechanically ventilated patients in intensive care (ABC trial), Lancet 371(9607):126 to 134, doi:10.1016/S0140-6736(08)60105-1.

## 24. Known gaps and limitations
Release finding: the definition's "withdrawal causes decompensation" is a counterfactual that is usually tested only by trial, and for some supports (ECMO, high-dose vasopressor) a trial is itself unsafe; the record allows an unsafe-to-trial rationale as evidence. The overlap with Physical dependence BCSO:0335 (glucocorticoid axis suppression) needs a profile rule. BCSOR:024 causes is used with an implicit withdrawal condition; a conditional causal relation would be cleaner.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
