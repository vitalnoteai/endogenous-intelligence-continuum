---
id: BCSO:0310
label: Composite endpoint
module: M02
parent: BCSO:0024
constraints: A34, A38, A46, A54
predicates: none
links:
  - BCSOR:118 BCSO:0024 | has member: each component is itself an outcome specification with its own definition and ascertainment
  - BCSOR:095 BCSO:0277 | aggregated by: a declared rule combines the components, by first occurrence, by count, or hierarchically
  - BCSOR:032 BCSO:0104 | has uncertainty: the composite estimate hides divergence between component-level effects
  - BCSOR:064 BCSO:0845 | maps to: a hierarchical analysis orders the components by importance instead of treating them as equivalent
  - BCSOR:103 BCSO:0481 | is about: the effect measure reported for a trial is computed on the composite, not on any one component
---
# BCSO:0310 Composite endpoint

## 1. Identity
ID BCSO:0310, label Composite endpoint, module M02 Function & State, release parent BCSO:0024 Outcome specification, tier 3.
Release definition (RC-3.0 draft): "An outcome specification defined as occurrence of any of several component outcomes, or a combination of them."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a specification, not an event. The parent Outcome specification BCSO:0024 fits exactly, and the distinction A46 draws between specification, realization and assessment matters more here than for a simple endpoint, because what is realized in a patient is always one component, never the composite. [authoring judgment]

## 3. Scope and distinctions
An instance names the components, each with its own definition and method of ascertainment, the combination rule, the time window, and the analysis that will be reported. Canonical instances: major adverse cardiovascular events, usually cardiovascular death, non-fatal myocardial infarction and non-fatal stroke; death or hospitalization for heart failure; and ventilator-free days, which is a composite of survival and duration on a single scale [S2, moderate] [S3, moderate].
- Outcome specification BCSO:0024: the parent; a composite is one whose satisfaction condition is disjunctive or aggregate.
- Surrogate endpoint BCSO:0309: substitutes a different quantity for the outcome of interest. A composite does not substitute; it pools. The two failure modes are different and the classes must not be merged.
- Outcome realization BCSO:0233 and Outcome assessment BCSO:0234: what actually happens to a patient and the judgment made about it. A composite is realized component by component (A46).
- Endpoint hierarchy BCSO:0845 (M27): the ordered alternative, in which components are ranked and compared in order rather than pooled.
- Aggregation rule BCSO:0277: the rule itself, which a composite cites; the class is the specification that uses it.
- Multiplicity BCSO:0365: a composite is one response to multiplicity, pooling events rather than testing several endpoints; it trades a multiplicity problem for an interpretation problem.

## 4. Necessary conditions
- Two or more component outcomes, each separately defined and separately ascertainable.
- A declared combination rule: first occurrence of any component, count of events, or a hierarchical comparison (A54).
- A common time window over which components are counted.
- Pre-specification: components and rule declared before the data are seen, since post hoc recomposition is not a composite endpoint but a selected result.

## 5. Required attributes
- `components[]` with definition, ascertainment method and adjudication process, `combination_rule`, `window`, `analysis_model`, `component_level_reporting` flag, `weights` where a weighted form is used, `prespecification_ref`, `scale` of the resulting variable (A53).

## 6. Connections
- is_a BCSO:0024 Outcome specification (frozen parent, M02).
- has member (BCSOR:118) BCSO:0024 Outcome specification: its members are themselves outcome specifications, which is why the class is a listing over its own parent class and why each component keeps its own definition and ascertainment.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: the combination rule is a declared aggregation, and A54 requires it to preserve the known loss.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the composite estimate carries not only sampling uncertainty but the unresolved question of whether the components moved together.
- maps to (BCSOR:064) BCSO:0845 Endpoint hierarchy: the ordered alternative, to which a composite can be converted when the components differ in importance.
- is about (BCSOR:103) BCSO:0481 Effect measure: the reported hazard ratio or risk difference is computed on the composite.
- Incoming: Study design BCSO:0839 and Study protocol BCSO:0840 in M27 are where it is pre-specified; Outcome assessment BCSO:0234 evaluates it; Surrogate endpoint BCSO:0309 is its sibling under BCSO:0024 and a frequent co-occurrence, since composites often include surrogate components.

## 7. Domain profile bindings
Not warranted: the composite as a construct has no terminology code, while each component typically does; a profile binds the component definitions and records the combination rule as structured metadata.

## 8. Physiological exemplar
Not warranted: a composite endpoint is a specification in a study protocol rather than a physiological entity, and the clinical content sits in field 12 and in the components it names.

## 9. Failure and pathophysiology
The characteristic failure is that components of very different importance are given equal weight, so a treatment effect driven by the least important and most frequent component, typically revascularization or hospitalization, is reported as an effect on the composite that includes death [S2, moderate] [S3, moderate]. Components can move in opposite directions and be hidden by pooling. Ascertainment differs between components, so a softer component is both more frequent and more susceptible to detection bias, especially in unblinded trials [S3, moderate]. A further failure is incoherent reporting: Cordoba and colleagues found that composite outcomes in published trials were often poorly defined and that the component contributions and their heterogeneity were frequently not reported [S3, moderate]. Reasoning fails when a clinician reads a composite result as applying to the component that matters to the patient in front of them [S2, moderate].

## 10. Observables and measurement
Each component is ascertained by its own procedure, ideally with blinded adjudication; the composite is then derived, commonly as time to first component event analysed by survival methods. Honest reporting requires the overall effect, the event count and effect for each component, and a statement of whether the component effects are consistent [S2, moderate] [S3, moderate]. Where components differ in importance, a win ratio or other hierarchical statistic reports the ordering explicitly [S4, moderate].

## 11. Temporal behaviour
The window matters twice: components have different natural time courses, so a short window favours the earliest-occurring component, and time-to-first-event analysis discards everything after the first event, including a later death preceded by a hospitalization [S4, moderate]. Methods that count recurrent events or that order outcomes hierarchically exist precisely because of this [S4, moderate].

## 12. Clinical reasoning use
Question: when a trial reports a benefit, on what exactly was the benefit, and does it include the outcome this patient cares about? The error from ignoring the class is reporting and believing a composite benefit that rests on its softest component; the release row's why_needed, that interpretation requires component-level weighting, holds, and the practical consequence is that a composite result should not be quoted to a patient without its component breakdown [S1, high] [S2, moderate].

## 13. Intervention and pharmacological evidence
Guidance on interpreting composite outcomes recommends that components be of similar importance, similar frequency and similar susceptibility to the intervention, and that component-level results always be reported [Evidence: expert consensus] [S2, moderate]. Reviews of published trials show these conditions are frequently unmet and that reporting of components is inconsistent [Evidence: observational] [S3, moderate]. Hierarchical methods such as the win ratio were developed to let the components' relative importance enter the analysis rather than the discussion [Evidence: expert consensus] [S4, moderate]. The ICH E9(R1) addendum requires the variable, including a composite, to be specified as part of the estimand rather than chosen later [Evidence: guideline] [S5, moderate].

## 14. Non-biological realization
An aggregate score combining multiple evaluation criteria, as the release row's translation note has it: a benchmark suite reported as one number, or a service level objective that is breached if any of several conditions is breached. The pathology transfers directly, since a suite average can improve because the easiest task improved [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For components C_1 … C_k over window W, the "any event" form is Y = 1 if ∃ i : C_i occurs in W, and the analysed quantity is time to first event T = min_i T_i, so the hazard of the composite is the sum of the cause-specific hazards under independent censoring, h(t) = Σ_i h_i(t). The treatment effect on the composite is therefore a frequency-weighted mixture of the component effects: a hazard ratio near one on a rare, severe component and well below one on a frequent, mild one gives a composite hazard ratio close to the latter. A weighted form assigns w_i to component i, which requires the weights to be declared and defended (A38, A54); the hierarchical form compares pairs of subjects on C_1, then on C_2 among ties, giving a win ratio of wins to losses [S4, moderate] [authoring judgment].

## 16. Parameters and ranges
- number of components in the specification | k_components | 2 or more, commonly 3 to 5 | count | [S2, moderate]
- component weights in a weighted composite | w_i | declared per protocol, summing to 1 | dimensionless | [authoring judgment]
- composite hazard as the sum of cause-specific hazards | h_composite | sum over i of h_i(t) | per unit time | [authoring judgment]
- win ratio under no treatment effect in a hierarchical analysis | WR_null | 1 | dimensionless | [S4, moderate]

## 17. Computational realization
A `CompositeEndpoint` specification object: components with their ascertainment, the combination rule, the window, and a derivation function from a subject's event record. RT04 (type and unit checker) refuses components of incompatible quantity kinds in a weighted form (A43); RT05 (semantic validator) refuses a composite result presented without per-component counts and effects, and refuses a composite whose components were changed after data lock without a provenance record (A33); RT12 pins the pre-specification; RT14 preserves the component structure when a result is compiled into a recommendation, so no downstream statement can silently promote a composite effect to a component effect (P015). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, but it bears on P006 EvidenceSufficient, since evidence stated only on a composite may not be sufficient for a use that concerns one component.

## 19. Executable check
`evaluate_composite(spec, subject_events)` refuses a specification with fewer than two components, with no combination rule or with no window; refuses to return a treatment effect without per-component counts and effects alongside it; refuses to apply a weighted form whose weights are undeclared; and refuses to answer a query about a single component from a composite-only result, returning UNKNOWN instead (A12).

## 20. Falsifier
If, across trials reporting both, component-level effects were consistently homogeneous and the composite effect was never driven disproportionately by its most frequent component, the interpretation hazard this record rests on would be unfounded and a composite could be read as applying to each of its components.

## 21. Competency questions
- Which components make up this endpoint, and how was each ascertained?
- Which component drove the observed effect, and did any component move the other way?
- Does the result support a claim about the outcome this patient cares about, or only about the pooled variable?

## 22. Axiom bindings
- A34 Semantic determinacy: components, rule, window and analysis are typed so the derived variable is reproducible.
- A38 Goal plurality: components of unequal importance require declared priorities or weights rather than an implicit equal weighting.
- A46 Outcome realization distinction: the composite is a specification; what a patient realizes is always a component.
- A54 Aggregation transparency: the combination rule is declared and the loss it causes, which component contributed, is preserved.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0310.
- S2: Montori VM, Permanyer-Miralda G, Ferreira-González I, Busse JW, Pacheco-Huergo V, Bryant D, Alonso J, Akl EA, Domingo-Salvany A, Mills E, Wu P, Schünemann HJ, Jaeschke R and Guyatt GH, 2005, Validity of composite end points in clinical trials, BMJ 330(7491):594 to 596.
- S3: Cordoba G, Schwartz L, Woloshin S, Bae H and Gøtzsche PC, 2010, Definition, reporting, and interpretation of composite outcomes in clinical trials: systematic review, BMJ 341:c3920.
- S4: Pocock SJ, Ariti CA, Collier TJ and Wang D, 2012, The win ratio: a new approach to the analysis of composite endpoints in clinical trials based on clinical priorities, European Heart Journal 33(2):176 to 182.
- S5: International Council for Harmonisation, 2019, ICH E9(R1) addendum on estimands and sensitivity analysis in clinical trials; section on the variable attribute, page to confirm.

## 24. Known gaps and limitations
Release finding: the definition's "or a combination of them" is vague, since it covers at least three materially different rules, any-occurrence, event counting and hierarchical comparison, which behave differently in analysis; the class is usable only with the rule declared, which field 4 requires. Release finding: the parent Outcome specification BCSO:0024 is also the parent of the components, so the "has member" link points to the same class as the parent; this is correct but reads oddly, and a relation for "has component outcome" would be clearer. Release finding: the tier 3 placement puts this class after Surrogate endpoint BCSO:0309 at tier 2 even though composites are at least as common in practice; nothing depends on this, but the two are frequently combined and would be better written together. Field 8 is marked not warranted because the class is an analytic specification; the clinical content is in field 12.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
