---
id: BCSO:0845
label: Endpoint hierarchy
module: M27
parent: Information content entity
constraints: A12, A35, A46, A49
predicates: none
links:
  - BCSOR:001 BCSO:0840 | part of: the ranked endpoints and their testing order are a section of the study protocol and analysis plan
  - BCSOR:118 BCSO:0024 | has member: each ranked endpoint is an outcome specification
  - BCSOR:118 BCSO:0309 | has member: surrogate endpoints, usually ranked secondary unless validated for the decision
  - BCSOR:118 BCSO:0273 | has member: the testing rule (fixed sequence, gatekeeping, alpha split) that controls multiplicity across the ranks
  - BCSOR:101 BCSO:0838 | derived from: the primary endpoint answers the primary research question
  - BCSOR:103 BCSO:0482 | is about: each confirmatory endpoint is tied to an estimand
---
# BCSO:0845 Endpoint hierarchy

## 1. Identity
ID BCSO:0845, label Endpoint hierarchy, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 3).
Definition: "An information content entity ranking a study's outcome specifications (primary, secondary, exploratory) to determine which govern conclusions and multiplicity control."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: an ordered list over outcome specifications with a testing rule. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a trial's single primary endpoint with ranked key secondary endpoints tested in fixed sequence; co-primary endpoints that must both succeed; a gatekeeping scheme splitting alpha between endpoint families [S1, high] [S2, high].
- Outcome specification BCSO:0024: one endpoint; the hierarchy ranks several.
- Estimand BCSO:0482: the precise target behind one endpoint; the hierarchy orders endpoints and so the estimands' claim status.
- Multiplicity BCSO:0365: the quality the hierarchy's testing rule controls.
- Study protocol BCSO:0840: the whole plan, of which the hierarchy is a part.
- Surrogate endpoint BCSO:0309: one kind of member, whose rank is a judgment about its validity for the decision.

## 4. Necessary conditions
- Two or more outcome specifications (with one, there is nothing to rank).
- An order or grouping that says which endpoint governs the main conclusion.
- A rule linking the order to error control. Without it the list is a description, not a hierarchy [S2, high].
- Fixed before unblinding.

## 5. Required attributes
- `protocol_ref` and version, `endpoints[]` each with `rank` (primary, key secondary, secondary, exploratory), `outcome_spec_ref`, `estimand_ref`; `co_primary` (all must succeed, or any), `testing_rule` (fixed sequence, Holm, gatekeeping, graphical), `alpha_allocation`, `date_fixed`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- part of (BCSOR:001) BCSO:0840 Study protocol.
- has member (BCSOR:118) BCSO:0024 Outcome specification.
- has member (BCSOR:118) BCSO:0309 Surrogate endpoint.
- has member (BCSOR:118) BCSO:0273 Decision rule: the testing rule.
- derived from (BCSOR:101) BCSO:0838 Research question.
- is about (BCSOR:103) BCSO:0482 Estimand.

## 7. Domain profile bindings
Not warranted: endpoint ranks are declared in protocols and registries; no terminology code identifies an endpoint hierarchy as such.

## 8. Physiological exemplar
PROPPR (1:1:1 versus 1:1:2 plasma, platelets and red cells in severe trauma) prespecified co-primary endpoints of 24-hour and 30-day all-cause mortality; neither differed significantly (30-day 22.4 percent versus 26.1 percent), while death from exsanguination at 24 hours, a secondary endpoint, was lower with 1:1:1 [S3, high]. The hierarchy is why the trial's headline is "no significant mortality difference" and the haemostasis finding is supportive, not confirmatory. [authoring judgment]

## 9. Failure and pathophysiology
Failures: outcome switching between registration and publication (62 percent of trials compared had at least one primary outcome changed, introduced or omitted [S4, high]); "spin" that foregrounds a significant secondary endpoint after a null primary; testing secondary endpoints at full alpha after the primary failed, which breaks a fixed-sequence rule [S2, high].

## 10. Observables and measurement
Agreement of reported primary and secondary endpoints with the registered and protocol hierarchy; whether testing stopped where the rule requires; alpha allocation stated in the analysis plan [S2, high] [S4, high].

## 11. Temporal behaviour
Fixed before enrolment, amendable only by dated amendment before unblinding; read at analysis and again whenever the result is cited. [authoring judgment]

## 12. Clinical reasoning use
Question: which result governs the conclusion of this study, and are the others confirmatory or supportive? The error from ignoring it is acting on a secondary or exploratory finding as if it were the primary answer [S1, high].

## 13. Intervention and pharmacological evidence
Guidance requires one or few prespecified primary endpoints that provide the most clinically relevant evidence, and multiplicity control for any secondary endpoint used to support a claim [Evidence: guideline] [S1, high] [S2, high].

## 14. Non-biological realization
Primary versus auxiliary metrics in a model evaluation plan: one declared headline metric (for example calibrated accuracy on a locked test set), with secondary metrics reported but not used for release claims unless tested in a declared order. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Ordered tuple H = ⟨(O_1, r_1), …, (O_n, r_n)⟩ with ranks r and testing rule T. Fixed-sequence: test H_1 at α; if rejected test H_2 at α; stop at the first non-rejection; family-wise error ≤ α [S2, high]. Confirmatory(O_i) ⇔ r_i ∈ {primary, key secondary} ∧ T reaches O_i. [authoring judgment]

## 16. Parameters and ranges
- PROPPR 30-day mortality, 1:1:1 versus 1:1:2 | m30_PROPPR | 0.224 vs 0.261 | proportion | [S3, high]
- trials with at least one primary outcome changed, introduced or omitted | p_outcome_switch | 0.62 | proportion | [S4, high]
- family-wise error under fixed-sequence testing | FWER_fs | at most alpha | probability | [S2, high]

## 17. Computational realization
An `EndpointHierarchy` structure inside the versioned protocol, with ranks, estimand links and the testing rule as code. RT05 (semantic validator) refuses to label a result confirmatory when its endpoint is exploratory or the testing rule did not reach it; RT07 (reasoning engine) weights secondary findings as supportive evidence. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names Endpoint hierarchy in its source basis; it shapes which evidence counts for P006, but enters through the evidence items, not as an argument.

## 19. Executable check
`confirmatory_status(result, H)` returns confirmatory, supportive or exploratory. It refuses a hierarchy with no primary endpoint, refuses one dated after unblinding, and refuses to mark a secondary result confirmatory when the fixed sequence stopped above it.

## 20. Falsifier
If secondary and exploratory findings in trials whose primary endpoint failed replicated as often as primary findings, ranking endpoints to govern conclusions would add nothing to reliability.

## 21. Competency questions
- What was the primary endpoint, and was it the one registered?
- Which secondary results are confirmatory under the testing rule?
- Was a significant finding the primary or a supportive one?

## 22. Axiom bindings
- A12 Uncertainty explicitness: supportive findings are labelled as such, not merged into the main claim.
- A35 Version provenance: the hierarchy in force is a dated protocol version.
- A46 Outcome realization distinction: endpoints are specifications, separate from realized outcomes and their assessment.
- A49 Estimand declaration: each confirmatory endpoint names its estimand.

## 23. Source register
- S1: International Council for Harmonisation, 1998, E9 Statistical Principles for Clinical Trials, section on primary and secondary variables.
- S2: US Food and Drug Administration, 2022, Multiple Endpoints in Clinical Trials: Guidance for Industry (final, October 2022).
- S3: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.
- S4: Chan AW, Hróbjartsson A, Haahr MT, Gøtzsche PC, Altman DG, 2004, Empirical evidence for selective reporting of outcomes in randomized trials: comparison of protocols to published articles, JAMA 291(20):2457 to 2465.

## 24. Known gaps and limitations
Release finding: definition and parent fit. No relation says the hierarchy "controls" Multiplicity BCSO:0365 (wanted relation: "controls / controlled by"); the testing rule is linked as a member Decision rule instead. BCSOR:103 is about BCSO:0482 Estimand is used because each endpoint maps to an estimand; strictly the hierarchy is about the endpoints. Win-ratio and other hierarchical composite endpoints rank outcomes within patients, a different sense of "hierarchy" that the definition does not cover. Sources cited from knowledge, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
