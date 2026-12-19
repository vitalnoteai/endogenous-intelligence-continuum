---
id: BCSO:0538
label: Constitutive activity
module: M20
parent: Disposition
constraints: A01, A02, A03, A34, A45
predicates: none
links:
  - BCSOR:117 BCSO:0635 | quality of: constitutive activity is borne by a receptor population
  - BCSOR:005 BCSO:0636 | constitutive activity is realized in signal transduction occurring with no agonist present
  - BCSOR:111 BCSO:0541 | inhibited by: an inverse agonist reduces it below basal
  - BCSOR:025 BCSO:0078 | contributes to: agonist-independent signalling contributes to dysfunction when an activating mutation raises it
  - BCSOR:102 BCSO:0520 | indicated by: a measurable baseline response above the no-receptor control on a concentration-response relationship indicates it
---
# BCSO:0538 Constitutive activity

## 1. Identity
ID BCSO:0538, label Constitutive activity, module M20 Pharmacodynamics & Modulation, RC-3.0 parent Disposition.
RC-3.0 definition: "Signalling by a target in the absence of any agonist, arising from spontaneous adoption of active states."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
The release definition reads as a process ("signalling ... in the absence of any agonist") while the release parent is Disposition. The record treats the class as the disposition of a target population to signal without agonist, realized in agonist-free signal transduction, and records the mismatch as a release finding in field 24. Under that reading the parent fits: the disposition is borne by the target population, is quantified as the fraction of receptors in an active state, and is realized rather than constituted by the signalling. [authoring judgment]

## 3. Scope and distinctions
An instance is the agonist-independent activity of a named target population in a named system: the basal activity of a GPCR in a receptor-overexpressing cell line, the raised basal activity of a thyrotropin receptor bearing an activating mutation, the basal tone of a receptor system in native tissue where it is demonstrable [S1, moderate] [S2, high].
- Inverse agonist (BCSO:0541, Tier 2): the ligand class defined by reducing this activity. Constitutive activity is its precondition: without it, an inverse agonist is indistinguishable from a neutral antagonist [S1, moderate].
- Efficacy BCSO:0521: the capacity to change activity on binding. Constitutive activity is activity without binding, so the two are independent, and a target with high constitutive activity can still be driven higher by an agonist.
- Agonist BCSO:0517: supplies activity; constitutive activity exists before any agonist.
- Receptor reserve (BCSO:0557, Tier 2): spare capacity at the response level, not baseline activity at the target level; a tissue can have both, neither, or either.
- Baseline state (BCSO:0462, Tier 1): the system-level reference against which change is measured. Constitutive activity is one contributor to a baseline, not the baseline itself.
- Tonic signalling (BCSO:0658, Tier 2): persistent signalling driven by continuous endogenous agonist. The two are distinguished only by withdrawing or blocking the endogenous agonist, which is the single most important experimental distinction for this class [S3, high].

## 4. Necessary conditions
- Signalling output above the output of an otherwise identical system without the target. Remove it and there is nothing to measure.
- Absence of agonist, including endogenous agonist, over the measurement period. Remove the demonstration of absence and the observation is tonic signalling, not constitutive activity (A03) [S3, high].
- Spontaneous adoption of active states as the mechanism, as against a constitutively bound ligand or a downstream leak.

## 5. Required attributes
- `target_ref`, `system_ref`, `basal_output` with unit, `no_receptor_control_output`, `agonist_depletion_method` (antagonist pretreatment, enzymatic removal, agonist-free preparation), `receptor_density` (B_max), `L_0` or the fitted equilibrium constant between active and inactive states, `inverse_agonist_test` and its result, `time` of determination (A02).

## 6. Connections
- is_a Disposition (upper level, not one of the 300).
- quality of (BCSOR:117) BCSO:0635 Receptor: the bearer is a receptor population, and because the quantity is a population fraction it is scale-bound rather than a property of a single molecule.
- realized in (BCSOR:005) BCSO:0636 Signal transduction: the disposition shows itself as transduction with no agonist present, which is what makes it measurable at all.
- inhibited by (BCSOR:111) BCSO:0541 Inverse agonist: reduction below basal by a ligand is both the clinical use and the operational test of the class.
- contributes to (BCSOR:025) BCSO:0078 Dysfunction: where a mutation stabilises active states, agonist-independent signalling drives disease without any ligand abnormality, which is a mechanism class that ligand-centred reasoning misses.
- indicated by (BCSOR:102) BCSO:0520 Concentration-response relationship: the curve's lower asymptote above the no-receptor control is the indicator; the baseline is not automatically zero, which is the reason E_0 is a required parameter in that record.
- Incoming: Inverse agonist BCSO:0541 requires it; Efficacy BCSO:0521 takes negative values only against it.

## 7. Domain profile bindings
Not warranted: external terminologies code activating receptor mutations as genetic variants and the resulting conditions as diseases, but carry no concept for the agonist-independent activity of a target population, which is the quantity this class names. [authoring judgment]

## 8. Physiological exemplar
The shared shock case does not turn on constitutive activity, and the record says so rather than forcing it: adrenoceptor signalling in shock is driven by a surge of endogenous catecholamines, which is tonic agonist-driven signalling and not this class [S3, high] [S4, high]. The honest exemplar from the same physiology is the distinction itself. Beta-adrenoceptors expressed at high density, as in heart failure models and in recombinant systems, show demonstrable basal activity, and some beta-blockers reduce it while others do not, which is why "beta-blocker" is not a single pharmacological action [S1, moderate] [S5, moderate]. The clearest clinical instance outside the cardiovascular system is an activating mutation of the thyrotropin receptor causing autonomous thyroid function with suppressed thyrotropin, in which the receptor signals with no ligand driving it [S2, high].

## 9. Failure and pathophysiology
Constitutive activity is both a normal property and a disease mechanism. Activating mutations in G-protein-coupled receptors produce agonist-independent signalling and the corresponding autonomous syndromes, in which measuring the ligand is uninformative because the ligand is not the problem [S2, high]. Measurement fails in two characteristic ways: residual endogenous agonist in a preparation masquerades as constitutive activity, and receptor overexpression amplifies a basal fraction that is negligible at native density, so a value measured in a recombinant line does not transfer to tissue [S1, moderate] [S3, high]. Reasoning fails when a baseline is assumed to be zero, which makes any inverse agonist effect invisible and misattributes a fall below baseline to an artefact.

## 10. Observables and measurement
Observable: basal signalling output with no agonist present, expressed as a fraction of the maximal agonist-driven output or as the fraction of receptors in the active state. Procedure: compare output with and without receptor expression; deplete or block endogenous agonist; apply a known inverse agonist and record the fall below baseline, which is the operational demonstration; vary receptor density, since constitutive activity rises with density [S1, moderate] [S3, high]. Units: response units of the declared measure, or dimensionless as a fraction. Limits: the no-receptor control and the demonstration of agonist absence are both mandatory, and a basal reading without them measures the assay, not the target (A03) [S3, high].

## 11. Temporal behaviour
The disposition persists for the lifetime of the target population and is continuously realized, so it has no onset or offset of its own; what changes on a clinical timescale is receptor density, which sets how much output the basal fraction produces. Receptor up-regulation during sustained blockade raises constitutive output over days and is one component of withdrawal rebound when the blocker is stopped [S4, high] [S5, moderate]. In an acute presentation the quantity is effectively constant, which is why it is treated as a parameter rather than a state variable.

## 12. Clinical reasoning use
Question: is this signalling being driven by a ligand, or is the target producing it on its own? The answer changes the whole plan: a ligand-driven problem is treated by reducing the ligand or blocking its site, an agonist-independent one by suppressing the target's own activity or removing the target, and measuring the ligand in the second case is actively misleading [S2, high]. The error from ignoring the class is to equate a normal or low agonist concentration with an inactive pathway, and to expect a neutral antagonist to help where only an inverse agonist can (A03) [S1, moderate].

## 13. Intervention and pharmacological evidence
Autonomously functioning thyroid nodules and familial non-autoimmune hyperthyroidism caused by activating thyrotropin receptor mutations are managed by removing or ablating the tissue rather than by modifying ligand supply, which is the clinical consequence of agonist-independent signalling [Evidence: observational] [S2, high]. Receptor-level work establishing spontaneous isomerisation to active states, and the negative efficacy of some antagonists against it, is the mechanistic foundation of the class [Evidence: mechanistic] [S1, moderate] [S6, high]. Whether constitutive activity matters at native receptor density for most therapeutic targets remains unsettled, and the record does not claim it does [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
The baseline output of a unit with no input: a default-mode activation, a bias term that fires a classifier without evidence, or a service that emits events on a timer whatever its queue contains. The transferable consequence is that suppressing the input does not suppress the output, so a controller that only gates inputs cannot reach the baseline, which is the computational statement of why a neutral antagonist is insufficient. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
In the two-state model the receptor isomerises between inactive R and active R*, with equilibrium constant L_0 = [R*]/[R] in the absence of ligand, so the basal active fraction is f_basal = L_0/(1 + L_0). A ligand with equal affinity for both states does not change f_basal (neutral antagonist); one preferring R* raises it (agonist); one preferring R lowers it (inverse agonist), the limiting attainable fraction being set by the ratio of its affinities for the two states. The observable baseline on a concentration-response curve is E_0 = E_max·f_basal plus any receptor-independent output, which is why E_0 is fitted and not assumed zero [S6, high] [S7, high].

## 16. Parameters and ranges
- isomerisation equilibrium constant between active and inactive states with no ligand | L_0 | target- and system-specific; small for most receptors at native density | dimensionless | [S6, high]
- basal active fraction of the receptor population | f_basal | L_0/(1 + L_0) | dimensionless | [S6, high]
- baseline response with no agent present, the observable form of this class | E_0 | measured, not assumed zero; reported against a no-receptor control | response units of the declared measure | [S7, high]
- maximal agonist-driven response against which the basal output is expressed | E_max | system- and agent-specific | response units of the declared measure | [S7, high]
- receptor density, which scales the output produced by a given basal fraction | B_max | preparation-specific; commonly tens to hundreds of fmol per mg membrane protein | fmol/mg protein | [S7, high]
- negative operational efficacy of an inverse agonist, measurable only against this class | tau | negative by definition for an inverse agonist; 0 for a neutral antagonist | dimensionless | [S6, high]

## 17. Computational realization
A `ConstitutiveActivity` record `{target_ref, system_ref, basal_output, no_receptor_control, agonist_depletion_method, L_0, B_max, inverse_agonist_test}` and a non-zero E_0 term in the target's response model. RT04 (type and unit checker) keeps L_0 and f_basal dimensionless and refuses to treat a basal output as a concentration; RT05 (semantic validator) refuses a constitutive activity assertion with no no-receptor control and no declared agonist depletion method, and refuses to transport a value measured in an overexpressing system to a native-density context (A03); RT06 (event-sourced state store) keeps the baseline as a measured parameter of the system rather than a default zero; RT07 (plan composer) routes a case with demonstrated agonist-independent signalling to inverse agonism or target removal rather than to orthosteric blockade; RT11 (monitor) tracks receptor density changes under chronic blockade as a rising contribution of basal activity and so as a rebound risk. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class bears on P018 MechanismMatched, since an action aimed at reducing ligand supply is not matched to an agonist-independent mechanism; on P006 EvidenceSufficient, because the no-receptor control and agonist depletion are the evidence that makes the claim admissible; and on P012 MappingEntitled, since a value from an overexpressing preparation is not entitled to be reused at native density [S8, high].

## 19. Executable check
`basal_activity(record)` validates and returns the basal active fraction with its evidence state. It refuses a value with no no-receptor control; refuses one with no declared method for excluding endogenous agonist; refuses to infer constitutive activity from a baseline response alone; refuses to reuse a value across preparations of different receptor density without a declared mapping; and refuses to score a fall below baseline as an artefact when an inverse agonist is recorded as present.

## 20. Falsifier
If, in the declared system, removing or fully blocking endogenous agonist abolished the basal output, the activity was tonic agonist-driven signalling and not constitutive. At class level: if no ligand could reduce a target's output below the baseline measured with agonist excluded, in any system and at any receptor density, there would be no agonist-independent active state for the class to name.

## 21. Competency questions
- Is this pathway's output being driven by a ligand, or does the target produce it with no ligand present?
- What evidence excludes residual endogenous agonist as the source of the measured baseline?
- Would a neutral antagonist help here, or is an inverse agonist or target removal required?

## 22. Axiom bindings
- A01 Contextualized identity: the quantity holds for a named target population, density and system.
- A02 State-time binding: the basal fraction is recorded with its time index, since receptor density changes.
- A03 Observation-state separation: a measured baseline is not the same as agonist-independent activity until the agonist is excluded.
- A34 Semantic determinacy: L_0, f_basal and E_0 have declared domains and units.
- A45 Reference contextuality: the value is reported against a named no-receptor control and preparation.

## 23. Source register
- S1: Milligan G, 2003, Constitutive activity and inverse agonists of G protein-coupled receptors: a current perspective, Molecular Pharmacology 64(6):1271 to 1276; page range not independently verified.
- S2: Hebrant A, van Staveren WCG, Maenhaut C, Dumont JE and Leclere J, 2011, Genetic hyperthyroidism: hyperthyroidism due to activating TSHR mutations, European Journal of Endocrinology 164(1):1 to 9; page range not independently verified.
- S3: Christopoulos A and Kenakin T, 2002, G protein-coupled receptor allosterism and complexing, Pharmacological Reviews 54(2):323 to 374.
- S4: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, receptor regulation and adrenergic transmission (chapter and page to confirm); not verified online in this pass.
- S5: Bond RA and Ijzerman AP, 2006, Recent developments in constitutive receptor activity and inverse agonism, and their potential for GPCR drug discovery, Trends in Pharmacological Sciences 27(2):92 to 96; page range not independently verified.
- S6: Leff P, 1995, The two-state model of receptor activation, Trends in Pharmacological Sciences 16(3):89 to 97.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P006, P012 and P018.

## 24. Known gaps and limitations
Release finding: the definition is phrased as a process ("Signalling by a target in the absence of any agonist") while the release parent is Disposition, so the class as written is both the activity and the propensity to show it. The record resolves this by treating the class as the disposition and the agonist-free signalling as its realization, but a later release should rewrite the definition as "the disposition of a target population to signal in the absence of agonist" or move the class under a process parent. Second finding: constitutive activity is a population-level fraction, so it is scale-bound in the sense of A53, yet nothing in the definition or the parent carries the scale; a value measured in an overexpressing line and a value at native density are different quantities with the same name. Third finding: the module has no class for the active and inactive conformational states themselves, so L_0 can only be stated as a parameter, and the two-state model that gives the class its mechanism has no ontological footing in the release. Wanted links: BCSOR:018 BCSO:0543 Maximal effect, Tier 2, since the baseline and the ceiling bound the same response axis, better asserted from that record; BCSOR:033 BCSO:0658 Tonic signalling, Tier 2 in M22, to carry the distinction this record makes in prose, which belongs as a link once that record exists.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
