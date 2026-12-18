---
id: BCSO:0752
label: Clonal selection
module: M25
parent: BCSO:0014
constraints: A02, A37, A53
predicates: none
links:
  - BCSOR:025 BCSO:0757 | clonal expansion and contraction contribute the memory population
  - BCSOR:018 BCSO:0766 | constrained by: self-reactive clones are deleted or inactivated before or during selection
  - BCSOR:015 BCSO:0046 | proliferation consumes energy, substrate and space
  - BCSOR:094 BCSO:0276 | the selection holds at the scale of a cell population, not a single cell
  - BCSOR:073 BCSO:0224 | expansion is characterized by its rate (division and death rates)
---
# BCSO:0752 Clonal selection

## 1. Identity
ID BCSO:0752, label Clonal selection, module M25 Defense, Immunity & Repair, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 2).
Definition: "Process in which detectors matching a present pattern are preferentially amplified and refined while non-matching ones are not."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A population-level process. Parent Process BCSO:0014 fits; Selection pressure BCSO:0338 is a close sibling but is defined around an intervention enriching less susceptible variants, the opposite direction of benefit (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is the antigen-driven expansion of matching lymphocyte clones, including affinity maturation of B cells by somatic hypermutation and selection in germinal centres [S1, high] [S2, high].
- Adaptive defense BCSO:0750: the whole mechanism (variation, selection, effector action, retention). Clonal selection is its selection step.
- Selection pressure BCSO:0338: enrichment of variants less susceptible to an intervention (antimicrobial resistance, tumour escape). Same mathematics, different beneficiary.
- Intra-system clonal evolution BCSO:0351: pathological clonal expansion of the system's own cells (neoplasia); the expanding clone is not a detector.
- Self-tolerance BCSO:0766: negative selection against self is the counterpart that removes rather than amplifies.

## 4. Necessary conditions
- A diverse detector population present before the pattern.
- Differential amplification by match to the present pattern.
- Refinement or retention of the selected detectors; without differential amplification there is only polyclonal activation.

## 5. Required attributes
- `pattern_ref`, `detector_population` with specificities, `expansion_fold`, `affinity_change`, `site` (lymph node, germinal centre), `interval` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0014 Process.
- contributes to (BCSOR:025) BCSO:0757 Defense memory: a fraction of the expanded clone survives contraction as memory [S1, high].
- constrained by (BCSOR:018) BCSO:0766 Self-tolerance: only clones that passed central and peripheral tolerance are available to select.
- consumes (BCSOR:015) BCSO:0046 Resource: proliferation is metabolically expensive.
- valid at scale (BCSOR:094) BCSO:0276 Scale: selection is a property of the population (A53).
- changes at rate (BCSOR:073) BCSO:0224 Rate of change: clone size changes at a rate set by division minus death.

## 7. Domain profile bindings
Not warranted: clonal selection is a mechanism inferred from population dynamics and sequencing, with no clinical terminology code of its own.

## 8. Physiological exemplar
In an acute viral infection antigen-specific CD8 T cells expand many thousandfold within about a week and then contract [S3, moderate]. In germinal centres, B cells with higher-affinity receptors after somatic hypermutation capture more antigen, receive more T-cell help and are preferentially expanded, so antibody affinity rises over weeks [S2, high]. Booster vaccination exploits the process: repeated exposure re-selects higher-affinity clones [S1, high].

## 9. Failure and pathophysiology
Failure modes: too few precursors (lymphopenia, ageing), selection of self-reactive clones (autoimmunity), exhaustion of chronically stimulated clones, and original antigenic sin, where recall of a previously selected clone crowds out a better new match [S1, high] [S4, moderate]. The reasoning error is assuming that more exposure always yields better detectors; chronic exposure can exhaust rather than refine [authoring judgment].

## 10. Observables and measurement
Antigen-specific T-cell frequency (tetramer staining, percent of CD8 cells), B-cell receptor or T-cell receptor repertoire sequencing (clonality indices), antibody affinity and avidity over time [S2, high]. Each is a population measure; a single cell does not show selection (A37).

## 11. Temporal behaviour
Expansion over about 5 to 8 days after T-cell priming, contraction over the next weeks, affinity maturation over weeks to months [S1, high] [S3, moderate].

## 12. Clinical reasoning use
Question: has a specific clone been selected, and is it the right one? Used in vaccine schedule design, in interpreting rising antibody avidity (recent versus past infection), and in monitoring minimal residual disease where clonal tracking distinguishes a malignant clone from a normal response [S1, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Booster doses rely on re-selection and raise antibody titres and affinity [Evidence: observational] [S1, high]. Antiproliferative immunosuppressants (mycophenolate, which inhibits inosine monophosphate dehydrogenase and so lymphocyte purine synthesis) block clonal expansion, which is how they prevent transplant rejection [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
Clonal-selection algorithms (CLONALG) amplify candidate solutions or detectors in proportion to their match and mutate them inversely to it, used for pattern recognition and optimization; in intrusion detection, detectors that match observed attacks are cloned and refined [S6, high]. Mapping kind: functional, close to structural for the algorithmic case; TM0. Boosting, which reweights toward learners that fit hard cases, is a looser heuristic analogue [authoring judgment].

## 15. Mathematical representation
For clone i with affinity a_i to pattern P: dN_i/dt = (rho·a_i^h/(K^h + a_i^h)·P − delta)·N_i, with mutation operator mu(a_i) applied at division in germinal-centre selection. Selection strength is the covariance of fitness with affinity (Price equation form): d(mean a)/dt = Cov(fitness, a)/mean fitness + mutation term.

## 16. Parameters and ranges
- antigen-specific CD8 T-cell expansion in acute viral infection | E_fold_CD8 | thousandsfold or more | fold | [S3, moderate]
- time to peak of primary T-cell expansion | t_peak_T | about 7 to 8 | days | [S1, high]

## 17. Computational realization
A `ClonalSelection` process record `{pattern, population_before, population_after, expansion_fold, affinity_series, scale}`. RT05 refuses a selection claim made from a single time point or a single cell; RT06 versions repertoire snapshots so expansion is reconstructable; RT11 flags chronic antigen exposure as a risk of exhaustion rather than refinement. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate takes clonal selection as input or output; it is a mechanism below the level at which the 18 predicates evaluate system state.

## 19. Executable check
`validate_clonal_selection(x)` refuses an instance with no before-and-after population measure, refuses one where the expanded detectors do not match the declared pattern, and refuses a claim asserted at the single-cell scale.

## 20. Falsifier
If detectors not matching the pattern expanded as much as matching ones (pure bystander proliferation), the response would be polyclonal activation, not clonal selection; Murali-Krishna and colleagues' finding that most expanded CD8 cells were antigen-specific is the kind of observation that supports the class, and its reversal would refute it for that case [S3, moderate].

## 21. Competency questions
- Which detectors were amplified, and do they match the pattern?
- Did affinity improve, or did a previously selected clone dominate?
- What stops the selection from favouring self-reactive clones?

## 22. Axiom bindings
- A02 State-time binding: selection is shown only by change between time points.
- A37 Multi-scale consistency: a population property is not projected to single cells.
- A53 Scale binding: the selection claim names the population scale.

## 23. Source register
- S1: Murphy K, Weaver C and Berg L, 2022, Janeway's Immunobiology, 10th edition, W. W. Norton; adaptive immune response chapters; edition and page to confirm.
- S2: Victora GD and Nussenzweig MC, 2012, Germinal centers, Annual Review of Immunology 30:429 to 457.
- S3: Murali-Krishna K et al., 1998, Counting antigen-specific CD8 T cells: a reevaluation of bystander activation during viral infection, Immunity 8(2):177 to 187.
- S4: Wherry EJ, 2011, T cell exhaustion, Nature Immunology 12(6):492 to 499.
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; immunosuppressants chapter; edition and page to confirm.
- S6: de Castro LN and Von Zuben FJ, 2002, Learning and optimization using the clonal selection principle, IEEE Transactions on Evolutionary Computation 6(3):239 to 251.

## 24. Known gaps and limitations
Parent Process BCSO:0014 is generic; the class is a selection process and could sit with Selection pressure BCSO:0338 under a shared "variant selection" parent that the release lacks. The relation set has no "selects" or "amplifies" relation, so the core of the class (detector matched to pattern) is carried in prose and attributes rather than links. Wanted link (Tier 3): acts on BCSO:0772 Detector repertoire (relation would be has member or a selection relation).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
