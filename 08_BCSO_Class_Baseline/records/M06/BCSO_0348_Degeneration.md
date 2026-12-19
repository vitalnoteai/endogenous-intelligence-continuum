---
id: BCSO:0348
label: Degeneration
module: M06
parent: BCSO:0090
constraints: A07, A08, A37, A53
predicates: none
links:
  - BCSOR:026 BCSO:0342 | degeneration is mediated by accumulating damage to components
  - BCSOR:111 BCSO:0747 | inhibited by: repair slows degeneration; degeneration proceeds when damage accrues faster than repair removes it
  - BCSOR:111 BCSO:0726 | inhibited by: component quality control (protein refolding and clearance) opposes the accumulation that drives it
  - BCSOR:025 BCSO:0775 | degeneration contributes to impairment of the component's structure or function
  - BCSOR:027 BCSO:0724 | degeneration is moderated by ageing, which lowers repair capacity and raises its rate
  - BCSOR:073 BCSO:0224 | changes at rate: degeneration has a characteristic rate of structural and functional loss
---
# BCSO:0348 Degeneration

## 1. Identity
ID BCSO:0348, label Degeneration, module M06 Dysfunction & Pathology, release parent BCSO:0090 Progression, tier 2.
Release definition (RC-3.0 draft): "Progressive loss of component structure and function from cumulative damage outpacing maintenance and repair, without a dominant external agent."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process: directional worsening over time, so parent Progression BCSO:0090 fits. Its distinguishing cause is an imbalance between damage accrual and repair rather than an identifiable agent. [authoring judgment]

## 3. Scope and distinctions
An instance names the component, the structural and functional loss, its rate, and the absence of a dominant external agent. Nigral dopaminergic neuron loss in Parkinson's disease and cartilage loss in osteoarthritis are instances [S1, high].
- Ageing BCSO:0724: decline in the absence of specific disease across the whole system. Test: degeneration is localized to a component and exceeds age-expected loss.
- Toxic injury BCSO:0356 and Infection BCSO:0758: damage with a dominant external agent. Test: MPTP-induced parkinsonism is toxic injury, not degeneration, though the cells lost are the same.
- Chronic failure BCSO:0089: a persistent failed state. Test: degeneration is the process; chronic failure may be its endpoint.
- Remodeling BCSO:0764: structural reorganization in response to load. Test: remodeling can preserve or change function adaptively; degeneration is loss.

## 4. Necessary conditions
- Progressive loss of structure and function of a named component over time.
- Cumulative damage exceeding maintenance and repair.
- No dominant external agent accounting for the loss (contributory exposures may exist).

## 5. Required attributes
- `component_ref`, `structure_marker` and `function_marker` with units, `rate` (per year), `onset_estimate`, `external_agents_considered[]`, `scale` (A53), `time` series (A02).

## 6. Connections
- is_a BCSO:0090 Progression (release parent).
- mediated by (BCSOR:026) BCSO:0342 Damage.
- inhibited by (BCSOR:111) BCSO:0747 Repair and BCSO:0726 Component quality control.
- contributes to (BCSOR:025) BCSO:0775 Impairment.
- moderated by (BCSOR:027) BCSO:0724 Ageing.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change.

## 7. Domain profile bindings
Not warranted: degeneration is domain-neutral; specific degenerative disorders have codes (Parkinson's disease, osteoarthritis) that belong in neurology and musculoskeletal profiles.

## 8. Physiological exemplar
Parkinson's disease: progressive loss of dopaminergic neurons of the substantia nigra pars compacta with alpha-synuclein aggregates (Lewy bodies); motor signs are commonly estimated to appear only after a large fraction of nigral neurons and striatal dopamine have been lost [S3, moderate]. Impaired protein quality control (proteostasis) and mitochondrial dysfunction are hallmarks of ageing that also drive degeneration [S2, high]. Osteoarthritis: progressive cartilage loss with subchondral bone change, driven by mechanical and biological imbalance between matrix damage and repair [S4, high].

## 9. Failure and pathophysiology
Redundancy and compensation hide degeneration until much structure is lost, so the first manifestation marks late disease [S3, moderate]. The reasoning failure is to infer a recent onset from recent symptoms, or to treat restored function from symptomatic therapy (levodopa) as halted degeneration (A07, A08) [authoring judgment].

## 10. Observables and measurement
Structure: imaging (dopamine transporter SPECT, joint-space narrowing on radiographs), histology [S3, moderate] [S4, high]. Function: rating scales (MDS-UPDRS) and performance tests. Rate is estimated from serial measures; one measure cannot show degeneration [authoring judgment].

## 11. Temporal behaviour
Years to decades; a long prodrome precedes diagnosis in Parkinson's disease (for example REM sleep behaviour disorder, hyposmia) [S3, moderate]. Rate is usually monotone at the component scale but can appear stepwise when reserve thresholds are crossed [authoring judgment].

## 12. Clinical reasoning use
Question: is this progressive loss due to a removable external agent, or to intrinsic damage-repair imbalance? The answer decides whether to search for and remove a cause (toxin, drug, infection) or to support function. Ignoring it misses drug-induced parkinsonism or labels a treatable cause as degeneration. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Levodopa and other dopaminergic drugs improve motor symptoms of Parkinson's disease; none is established to slow neuron loss [Evidence: guideline] [S5, high].
- Osteoarthritis management is exercise, weight loss and analgesia, with joint replacement for end-stage disease; no drug is established to halt cartilage loss [Evidence: guideline] [S4, high].

## 14. Non-biological realization
Bit rot and software entropy: cumulative small corruptions and dependency drift that outpace maintenance without a single attacker; gradual model drift or catastrophic forgetting under continual updates [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Component structure S(t) with dS/dt = −g(t) + r(S, t), damage accrual g ≥ 0 and repair r ≥ 0. Degeneration holds over an interval when g > r throughout, so S declines; function F = h(S) with h flat above a reserve threshold S_th and falling below it, which is why manifestation lags loss. Absence of a dominant agent: no single exposure term accounts for most of g [authoring judgment].

## 16. Parameters and ranges
- structural reserve threshold before manifestation | S_th | profile-specific fraction of intact structure | dimensionless | [authoring judgment]
- net loss rate | k_deg | g minus r, component-specific | fraction per year | [authoring judgment]

## 17. Computational realization
A `Degeneration` process record with time series of structure and function markers and an `external_agents_considered` list. RT07 (reasoning engine) keeps toxic, infective and drug causes in the differential until excluded (A11); RT11 (monitor) estimates rate from serial values; RT05 (semantic validator) refuses to infer halted degeneration from improved function under symptomatic therapy. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Degeneration in its source basis; it bears on P009 Recovered only by making recovery claims inapplicable to progressive loss.

## 19. Executable check
`check_degeneration(d)` refuses a degeneration record from a single time point, refuses one with no list of external agents considered, and refuses a "slowed" claim based on function under symptomatic treatment alone.

## 20. Falsifier
If removing an identified exposure halted and reversed the loss, a dominant external agent was present and the process was injury, not degeneration.

## 21. Competency questions
- Is the loss progressive on serial measurement, and at what rate?
- Has a dominant external agent been excluded?
- How much structure has been lost before function declined?

## 22. Axiom bindings
- A07 Compensation distinction: function can be preserved while degeneration continues.
- A08 Health beyond output: normal current function does not exclude degeneration.
- A37 Multi-scale consistency: neuron loss does not project linearly to motor function.
- A53 Scale binding: degeneration is asserted at a named component scale.

## 23. Source register
- S1: Kumar V, Abbas AK and Aster JC, 2020, Robbins and Cotran Pathologic Basis of Disease, 10th edition, Elsevier; edition and page to confirm.
- S2: López-Otín C, Blasco MA, Partridge L, Serrano M and Kroemer G, 2013, The hallmarks of aging, Cell 153(6):1194 to 1217.
- S3: Kalia LV and Lang AE, 2015, Parkinson's disease, Lancet 386(9996):896 to 912.
- S4: Hunter DJ and Bierma-Zeinstra S, 2019, Osteoarthritis, Lancet 393(10182):1745 to 1759.
- S5: National Institute for Health and Care Excellence, 2017, Parkinson's disease in adults, guideline NG71.

## 24. Known gaps and limitations
Release finding: "without a dominant external agent" is a negative criterion that depends on what was searched for; it should be relative to a declared differential. Genetic causes (monogenic Parkinson's) are internal, so they fit. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
