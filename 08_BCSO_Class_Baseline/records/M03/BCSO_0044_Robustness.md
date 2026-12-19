---
id: BCSO:0044
label: Robustness
module: M03
parent: System quality
constraints: A06, A31, A08
predicates: P009
links:
  - BCSOR:019 BCSO:0061 | perturbed by: robustness is defined against a class of perturbations
  - BCSOR:027 BCSO:0281 | moderated by: redundancy changes how robust the system is
  - BCSOR:064 BCSO:0284 | maps to: low robustness to a perturbation class is fragility
---
# BCSO:0044 Robustness

## 1. Identity
ID BCSO:0044, label Robustness, module M03 Regulation & Control, RC-3.0 parent System quality.
RC-3.0 definition: "Ability to preserve specified function or constraints despite a defined class of perturbations or uncertainties."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A system quality relative to a perturbation class. Parent "System quality" is upper level. [authoring judgment]

## 3. Scope and distinctions
- Stability BCSO:0043: trajectories return or stay bounded; robustness is preserving function across a class.
- Resilience BCSO:0077: recovering after function is lost; robustness is not losing it.
- Reserve capacity BCSO:0050: one source of robustness.
- Fragility BCSO:0284: the converse, relative to a perturbation class.

## 4. Necessary conditions
- A specified function or constraint.
- A defined class of perturbations or uncertainties.
- Preservation of the function across the class.

## 5. Required attributes
- `function_ref`, `perturbation_class` (with magnitude range), `preserved_measure`, `mechanisms` (reserve, redundancy, feedback).

## 6. Connections
- is_a System quality (release parent, upper level).
- perturbed by (BCSOR:019) BCSO:0061 Perturbation: acute blood loss of a stated size.
- moderated by (BCSOR:027) BCSO:0281 Redundancy: parallel defences (neural, hormonal, renal) raise robustness to blood loss.
- maps to (BCSOR:064) BCSO:0284 Fragility: low robustness against a class is fragility to it.

## 7. Domain profile bindings
Not warranted: Robustness is a neutral property with no clinical code.

## 8. Physiological exemplar
Healthy young adults preserve arterial pressure through acute loss of up to roughly 30 percent of blood volume, but tolerance to central hypovolaemia varies widely between individuals in lower body negative pressure studies [S1, high] [S2, moderate].

## 9. Failure and pathophysiology
Robustness is lower in the elderly, in patients on beta blockers or with cardiac disease, and in hypothermia, so the same bleed decompensates them sooner [S1, high].

## 10. Observables and measurement
Measured experimentally as tolerance to a graded perturbation, for example the lower body negative pressure level at which presyncope occurs [S2, moderate]. Clinically, robustness is inferred from history (age, medications, comorbidity) rather than measured.

## 11. Temporal behaviour
Robustness erodes as compensation continues: reserve is used and burden accumulates, so the patient is less robust to a second hit an hour later than at the start [S2, moderate].

## 12. Clinical reasoning use
Ask "robust to what, and how much?" An elderly patient on beta blockers with a modest bleed may be less robust than a young patient with a larger one. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: robustness is a system property; interventions that raise it (restoring volume, warming) act through specific mechanisms recorded with those classes.

## 14. Non-biological realization
N-1 security in power systems: the system preserves supply after loss of any single element [S3, high]. Mapping kind: functional; claims that N-1 thinking transfers to physiology are heuristic, TM0.

## 15. Mathematical representation
For function F and perturbation class D: robust if F(x(t; d)) ∈ F_req for all d ∈ D over the horizon; the robustness margin is the largest perturbation size for which this holds. [authoring judgment]

## 16. Parameters and ranges
- acute blood loss tolerated with preserved systolic pressure in healthy adults | L_tol | up to about 30 | percent of blood volume | [S1, high]

## 17. Computational realization
A margin computed per function and perturbation class (RT07 simulation or rule adapters as evidence). RT05 refuses a robustness claim without a declared perturbation class (A31). P009 Recovered names this class in its release source, so recovery checks read a robustness margin [S4, high].

## 18. Predicate roles
- P009 Recovered(Z_[t:t+H], Profile): input. P009 lists BCSO:0044 in its release source basis; recovery requires that the system is not only back in range but robust enough to stay there across the horizon [S4, high]. [authoring judgment]

## 19. Executable check
`robustness(function, perturbation_class)` returns the margin. It refuses without a declared class or required function level.

## 20. Falsifier
If perturbations inside the declared class cause loss of the specified function, the robustness claim is false.

## 21. Competency questions
- How much more loss could this patient take before function fails?
- Is this patient robust enough to be called recovered?

## 22. Axiom bindings
- A06 Reserve contextuality: robustness depends on reserve defined against demand.
- A31 Boundary-condition obligation: robustness claims state their perturbation class.
- A08 Health beyond output: in-range output without robustness is not health.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S2: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11, 1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S3: Kundur P, 1994, Power System Stability and Control, McGraw-Hill.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009.

## 24. Known gaps and limitations
P009's text inherited from RC-2.2 does not say how robustness enters the predicate, so the input role is an interpretation.
Source check 2026-12-18: Convertino et al. 2021 corrected from issue 11(1) to 11(2), pages 1531 to 1574, DOI added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
