---
id: BCSO:0463
label: Critical period
module: M14
parent: BCSO:0229
constraints: A02, A36, A53
predicates: none
links:
  - BCSOR:109 BCSO:0727 | phase of: a critical period is an interval within a developmental process
  - BCSOR:069 BCSO:0220 | starts at: the window opens at a developmental onset (for example eye opening and patterned visual input)
  - BCSOR:069 BCSO:0221 | ends at: the window closes at an offset after which the same exposure no longer has lasting effect
---
# BCSO:0463 Critical period

## 1. Identity
ID BCSO:0463, label Critical period, module M14 Temporal Semantics, release parent BCSO:0229 Phase, tier 2.
Release definition (RC-3.0 draft): "A time window in a system's development during which an exposure has lasting effects on structure or function that the same exposure does not produce at other times."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A temporal interval within a developmental process, picked out by a dispositional contrast (lasting effect inside, none outside). Parent Phase fits. A "sensitive period", where effects are larger but not absent outside, is a weaker form the definition does not cover (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the developmental process, the exposure, the window bounds and the lasting effect: "kitten visual cortex, monocular deprivation, roughly weeks 4 to 12 after birth, permanent shift of ocular dominance".
- Phase BCSO:0229: any ordered interval of a process; a critical period is one defined by exposure sensitivity.
- Oscillation phase BCSO:0468: a position within a cycle; a homonym risk.
- Developmental process BCSO:0727 (Tier 2): the process the window lies in.
- Plasticity BCSO:0675 (Tier 1): the disposition to change; a critical period is when plasticity for a given input is high.
- Observation window BCSO:0230: a window for measurement, not for susceptibility.

## 4. Necessary conditions
- A developmental process of a named system.
- A named exposure whose lasting effect is demonstrated inside the window.
- The same exposure outside the window produces no comparable lasting effect.

## 5. Required attributes
- `system_ref`, `process_ref`, `exposure_ref`, `start` and `end` (age or developmental stage, with uncertainty; A02), `effect` (structure or function, direction), `scale` (A53), `evidence_ref`, `reopenable` (whether interventions can reopen plasticity).

## 6. Connections
- is_a BCSO:0229 Phase (release parent).
- phase of (BCSOR:109) BCSO:0727 Developmental process.
- starts at (BCSOR:069) BCSO:0220 Onset.
- ends at (BCSOR:069) BCSO:0221 Offset.
- Incoming: Structural plasticity BCSO:0711 and Unsupervised learning BCSO:0712 are moderated by it.

## 7. Domain profile bindings
Not warranted: critical periods are defined per system and exposure; no terminology codes them as a class.

## 8. Physiological exemplar
Hubel and Wiesel showed that closing one eye in kittens shifts cortical ocular dominance permanently only during a window that begins around the fourth week after birth, is most sensitive in the following weeks, and declines by about three months; the same deprivation in adult cats has little effect [S1, moderate]. In children, amblyopia responds better to treatment at younger ages [S2, moderate]. In life-course epidemiology, critical-period models hold that exposures at specific developmental times have lasting effects on later disease risk [S3, high].

## 9. Failure and pathophysiology
Missed windows produce permanent deficits (untreated congenital cataract leading to lifelong amblyopia); harmful exposures in a window cause lasting damage that later removal does not undo. Reasoning fails by assuming any exposure-effect relation is time-invariant, or by assuming a closed window can never reopen [S1, moderate] [S2, moderate] [authoring judgment].

## 10. Observables and measurement
Windows are mapped by applying the same exposure at different ages and measuring the lasting effect (for example ocular dominance histograms, visual acuity after treatment) [S1, moderate] [S2, moderate].

## 11. Temporal behaviour
Windows last days to years depending on system; onset and closure are graded, not sharp, and closure can be delayed by deprivation of the relevant input [authoring judgment].

## 12. Clinical reasoning use
Question: does the timing of this exposure or treatment relative to development change its lasting effect? Ignoring the class leads to delaying treatment that only works early (amblyopia, congenital hearing loss) or to discounting early exposures as irrelevant. [authoring judgment]

## 13. Intervention and pharmacological evidence
Amblyopia treatment (patching or atropine penalization) improves acuity more in younger children, with smaller but non-zero response in older children, which marks a graded sensitive period rather than an absolute critical period [Evidence: RCT] [S2, moderate].

## 14. Non-biological realization
A pretraining or early fine-tuning window in a learning system whose data have effects later training does not undo; the translation note's mapping is heuristic, since evidence that such windows are irreversible in machine learning is limited [authoring judgment]. Mapping kind: heuristic; TM0.

## 15. Mathematical representation
Lasting effect E of exposure x applied at developmental time a: E(x, a) = s(a) · g(x), with sensitivity s(a) > 0 for a ∈ [a_open, a_close] and s(a) ≈ 0 outside (critical period); s(a) graded but non-zero outside the window defines a sensitive period [S3, high] [authoring judgment].

## 16. Parameters and ranges
- approximate onset of susceptibility to monocular deprivation in kittens | a_open_kitten | about 4 | weeks after birth | [S1, moderate]
- approximate end of susceptibility to monocular deprivation in kittens | a_close_kitten | about 12 | weeks after birth | [S1, moderate]

## 17. Computational realization
A `CriticalPeriod` interval attached to a developmental process in the profile `{system_ref, exposure_ref, start, end, effect, evidence_ref}`. RT07 (reasoning engine) weights exposures by whether they fell in a declared window; RT08 (planner) flags time-limited interventions whose window is closing; RT05 (semantic validator) refuses to apply a window defined for one species or exposure to another. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Critical period; it constrains exposure and intervention timing upstream of any predicate.

## 19. Executable check
`in_critical_period(system, exposure, age)` returns TRUE, FALSE or UNKNOWN; it refuses an exposure not declared for the window, refuses bounds transferred across species without a declared mapping, and refuses a window with end before start.

## 20. Falsifier
If the same exposure produced the same lasting effect regardless of developmental timing, there is no critical period for that exposure and system.

## 21. Competency questions
- Did this exposure fall within a critical period for this outcome?
- How long does the window for this treatment remain open?
- Is this a strict critical period or a graded sensitive period?

## 22. Axiom bindings
- A02 State-time binding: the window is defined by developmental time.
- A36 Reversibility awareness: effects induced in the window are hard or impossible to reverse.
- A53 Scale binding: windows differ between cellular and organism-level outcomes.

## 23. Source register
- S1: Hubel DH and Wiesel TN, 1970, The period of susceptibility to the physiological effects of unilateral eye closure in kittens, Journal of Physiology 206(2):419 to 436.
- S2: Holmes JM, Lazar EL, Melia BM et al. (Pediatric Eye Disease Investigator Group), 2011, Effect of age on response to amblyopia treatment in children, Archives of Ophthalmology 129(11):1451 to 1457.
- S3: Ben-Shlomo Y and Kuh D, 2002, A life course approach to chronic disease epidemiology: conceptual models, empirical challenges and interdisciplinary perspectives, International Journal of Epidemiology 31(2):285 to 293.

## 24. Known gaps and limitations
Release finding: the definition requires that the exposure has no such effect at other times, which is a strict critical period; most clinical windows (amblyopia, language) are graded sensitive periods. Suggest adding "or a markedly greater effect". No release relation links the window to the exposure it is critical for (BCSOR:125 has exposure runs from a system to an exposure); the exposure is an attribute. Wished relation: "window of susceptibility for". The kitten bounds in field 16 are approximate and should be confirmed against S1's figures.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
