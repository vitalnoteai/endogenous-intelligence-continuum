---
id: BCSO:0040
label: Allostatic adaptation
module: M03
parent: Adaptive process
constraints: A38, A07
predicates: none
links:
  - BCSOR:039 BCSO:0028 | targets: allostasis changes reference signals
  - BCSOR:022 BCSO:0070 | increases burden on: sustained allostasis accumulates allostatic load
  - BCSOR:020 BCSO:0052 | responds to: it responds to anticipated or sustained demand
---
# BCSO:0040 Allostatic adaptation

## 1. Identity
ID BCSO:0040, label Allostatic adaptation, module M03 Regulation & Control, RC-3.0 parent Adaptive process.
RC-3.0 definition: "State- or context-dependent adjustment of regulatory targets, priorities, or control strategy to meet anticipated or sustained demand."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An adaptive process acting on targets, priorities or strategy. Parent "Adaptive process" is upper level. [authoring judgment]

## 3. Scope and distinctions
- Homeostatic regulation BCSO:0039: holds targets; allostasis moves them.
- Adaptive control BCSO:0038: changes controller parameters or model; allostasis changes what is being aimed for and in what priority.
- Allostatic load BCSO:0070: the cumulative cost of allostasis.

## 4. Necessary conditions
- Adjustment of targets, priorities or strategy.
- Driven by state, context or anticipated or sustained demand.

## 5. Required attributes
- `adjusted` (targets, priorities or strategy), `driver`, `direction`, `duration`, `cost`.

## 6. Connections
- is_a Adaptive process (release parent, upper level).
- targets (BCSOR:039) BCSO:0028 Reference signal: baroreflex set point raised in exercise.
- increases burden on (BCSOR:022) BCSO:0070 Allostatic load: sustained stress hormones carry long-term cost.
- responds to (BCSOR:020) BCSO:0052 Demand: anticipated or sustained demand.

## 7. Domain profile bindings
Not warranted: Allostatic adaptation is a neutral class; specific mechanisms carry codes in domain profiles.

## 8. Physiological exemplar
In haemorrhage, flow priorities are reassigned: brain and heart perfusion are protected while skin, gut, muscle and kidney flow are cut, a change in priority rather than a change in a single set point [S1, high]. The allostasis concept was introduced by Sterling and Eyer [S2, high] and extended by McEwen [S3, high].

## 9. Failure and pathophysiology
Sustained reprioritization has a cost: prolonged splanchnic and renal hypoperfusion during compensation contributes to gut barrier injury and acute kidney injury after resuscitation [S4, moderate].

## 10. Observables and measurement
Seen as regional differences: cool peripheries and low urine output with preserved mentation indicate that perfusion has been reprioritized [S5, high].

## 11. Temporal behaviour
Priority shifts occur within seconds to minutes of haemorrhage; target resets in chronic stress occur over days to months [S1, high] [S3, moderate].

## 12. Clinical reasoning use
Preserved consciousness with cold, mottled limbs and no urine is not stability; it is the body choosing which organs to sacrifice. Reading the priority shift is reading how hard the system is working. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: allostasis is an endogenous reprioritization, and no established intervention acts on it as such; interventions restore volume or flow and are recorded in M09.

## 14. Non-biological realization
Load shedding in a grid emergency: lower-priority feeders are disconnected to protect critical loads. Mapping kind: functional; TM0 for any physiological claim. [authoring judgment]

## 15. Mathematical representation
A context-dependent target and priority vector r(c), w(c) in a weighted control objective J = Σ w_i(c) (x_i − r_i(c))², with c the demand context. [authoring judgment]

## 16. Parameters and ranges
- fraction of resting cardiac output to the kidneys (falls in haemorrhage) | f_renal | about 0.2 to 0.25 at rest | dimensionless | [S1, high]

## 17. Computational realization
A governed change to target and priority sets in the context (versioned in RT06). RT05 requires that conflicting objectives have declared priorities (A38) and records the cost of each reprioritization so P003 StrainedCompensation can see accumulated burden. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Allostatic adaptation; its costs feed P003 through Adaptive burden BCSO:0069 and Allostatic load BCSO:0070.

## 19. Executable check
`reprioritize(context, new_weights, driver)` refuses a change with no driver or that leaves two conflicting objectives without priority.

## 20. Falsifier
If regional perfusion stays proportionate across a demand that is supposed to trigger reprioritization, no allostatic adjustment occurred.

## 21. Competency questions
- Which organs is the body protecting and which is it sacrificing?
- How long has this reprioritization been running, and what has it cost?

## 22. Axiom bindings
- A38 Goal plurality: conflicting objectives need explicit priorities.
- A07 Compensation distinction: reprioritization can hold headline output while deficits persist elsewhere.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia; cardiac output distribution and circulatory shock (chapter/page not verified); verified 2026-12-18.
- S2: Sterling P and Eyer J, 1988, Allostasis: a new paradigm to explain arousal pathology, in Fisher S and Reason J (eds), Handbook of Life Stress, Cognition and Health, Wiley.
- S3: McEwen BS, 1998, Protective and damaging effects of stress mediators, New England Journal of Medicine 338(3).
- S4: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11, 1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
Whether acute flow redistribution in haemorrhage counts as "allostasis" or as homeostatic regulation with fixed priorities is a conceptual choice; the record adopts the release definition's "priorities" wording to include it.
Source check 2026-12-18: Convertino et al. 2021 corrected from issue 11(1) to 11(2), pages 1531 to 1574, DOI added.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
