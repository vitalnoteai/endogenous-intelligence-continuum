---
id: BCSO:0405
label: Intervention fidelity
module: M09
parent: Quality
constraints: A03, A05, A20, A26
predicates: P017
links:
  - BCSOR:117 BCSO:0133 | quality of: fidelity inheres in a delivered intervention
  - BCSOR:008 BCSO:0194 | has target: fidelity is judged against the order (and the regimen it carries) as reference
  - BCSOR:010 BCSO:0236 | sensed by: fidelity is known only from observation of delivery (pump logs, administration records, audit, direct observation)
  - BCSOR:025 BCSO:0579 | contributes to: delivery as specified is one contributor to the exposure the system receives
---
# BCSO:0405 Intervention fidelity

## 1. Identity
ID BCSO:0405, label Intervention fidelity, module M09 Intervention & Treatment Logic, release parent Quality (upper level).
Release definition (RC-3.0 draft, Tier 1): "Degree to which a delivered intervention matches its specification in content, dose, timing, route and technique."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a delivered intervention, graded against its specification. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the delivered intervention, its specification, the dimension (content, dose, timing, route, technique) and a graded value: a noradrenaline infusion ordered at 0.1 micrograms/kg/min that ran at that rate for 52 of 60 minutes, with an 8-minute gap during a syringe change, has dose-and-timing fidelity of about 87 percent for that hour [authoring judgment].
- Adherence BCSO:0400: the behaviour of the agent the regimen was agreed with (often the patient). Fidelity is about delivery by the provider or system. Test: who carried out the act?
- Implementation failure BCSO:0437: the process of failing to deliver so that response cannot be assessed. Fidelity is the graded quality; implementation failure is declared when fidelity falls below a profile threshold on a material dimension.
- Dosing regimen BCSO:0402 and Order BCSO:0194: the specification; fidelity compares delivery with them.
- Dose or intensity BCSO:0141: specified quantity. Earlier records noted no class separated specified from delivered dose; fidelity carries that separation.

## 4. Necessary conditions
- A specification of the intervention exists.
- A delivered intervention is observed.
- A comparison on at least one named dimension. Without observation of delivery, fidelity is UNKNOWN (A03).

## 5. Required attributes
- `intervention_ref`, `specification_ref`, `dimensions[]` with value each (content, dose, timing, route, technique), `method` of observation, `interval` (A02), `threshold` for material deviation.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0133 Intervention: the delivered noradrenaline infusion.
- has target (BCSOR:008) BCSO:0194 Order: the order and its regimen are the reference; "has target" stands in for "assessed against" (field 24).
- sensed by (BCSOR:010) BCSO:0236 Observation act: smart-pump logs, medication administration record, audit.
- contributes to (BCSOR:025) BCSO:0579 Exposure.
- Incoming: Implementation failure BCSO:0437 is indicated by low fidelity.

## 7. Domain profile bindings
Not warranted: fidelity frameworks (Carroll, NIH Behavior Change Consortium) are methods in research and quality profiles, and there is no single external code for the class.

## 8. Physiological exemplar
A short half-life drug is sensitive to timing fidelity: with noradrenaline half-life about 2.4 minutes, an interruption of a few minutes during a syringe or line change lowers plasma level substantially and MAP can fall within minutes [S4, moderate] [authoring judgment]. This is why vasopressor bag changes are often done with a second pump primed ("double pumping") [authoring judgment].

## 9. Failure and pathophysiology
Low fidelity arises from pump programming errors, wrong concentration, line disconnection or infiltration, delays, and protocol drift [authoring judgment]. In trials, unmeasured low fidelity biases toward the null and can make an effective intervention look ineffective [S2, high]. The reasoning failure is treating the order as the delivery (A03).

## 10. Observables and measurement
Fidelity is measured per dimension: delivered dose versus ordered (pump logs), time from order to start, route and site checks, technique checklists [S2, high] [S3, high]. Carroll and colleagues frame adherence to the intervention (content, coverage, frequency, duration) as the core measure, with moderators such as complexity and facilitation [S2, high].

## 11. Temporal behaviour
Fidelity is assessed over the interval that matters for the response window; it can be high on average and fail briefly at a critical moment, so the profile states the aggregation interval [authoring judgment].

## 12. Clinical reasoning use
Question: was the intervention actually delivered as specified, before we conclude anything from the response? Ignoring the class misreads delivery failures as nonresponse [authoring judgment].

## 13. Intervention and pharmacological evidence
Planning, monitoring and reporting treatment fidelity is recommended for behaviour-change trials [Evidence: expert consensus] [S3, high]. A conceptual framework for implementation fidelity sets out content, dose, coverage and moderators [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
Plan-execution fidelity in automation: a deployment pipeline that was specified to roll out to 10 percent of hosts over 30 minutes, checked against logs that show 25 percent in 5 minutes. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For each dimension k, fidelity F_k ∈ [0, 1] compares delivered x_k with specified s_k, for example F_dose = ∫ min(u_del(t), u_spec(t)) dt / ∫ u_spec(t) dt over the interval. Overall fidelity is not a single scalar unless the profile declares an aggregation rule; the default is the vector (F_content, F_dose, F_timing, F_route, F_technique) [authoring judgment].

## 16. Parameters and ranges
- noradrenaline elimination half-life, setting the timing tolerance for interruptions | t_half | about 2.4 | min | [S4, moderate]

## 17. Computational realization
An `InterventionFidelity` vector attached to a delivered intervention, computed by RT11 (monitor) from administration events in RT06 (event-sourced state store) against the regimen. RT05 (semantic validator) refuses fidelity with no observation of delivery; RT07 (differential and inference engine) reads it before accepting nonresponse; below the profile threshold it produces an Implementation failure BCSO:0437 event. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired: low fidelity on a material dimension is evidence of implementation failure, one of P017's listed triggers [S5, high]. P017 does not name this class; binding by authoring judgment.

## 19. Executable check
`fidelity(intervention, spec, interval)` returns a vector per dimension. It refuses to compute fidelity from the order alone, refuses an aggregate score without a declared aggregation rule, and returns UNKNOWN for any dimension with no delivery observation.

## 20. Falsifier
If measured fidelity on a dimension (dose, timing) did not relate to exposure or response for an intervention with an established dose-response, that dimension would not be worth tracking for it.

## 21. Competency questions
- Was the intervention delivered as specified, dimension by dimension?
- Did a delivery gap coincide with the response failure?
- Is fidelity low enough to declare implementation failure?

## 22. Axiom bindings
- A03 Observation-state separation: the order is not the delivery.
- A05 Action is not success: delivering an action does not show it was delivered as specified, nor that it worked.
- A20 Nonresponse reassessment: adequate exposure requires adequate fidelity.
- A26 Audit reconstructability: delivery events must be reconstructable.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/source/class_additions.csv, row BCSO:0405.
- S2: Carroll C, Patterson M, Wood S, Booth A, Rick J and Balain S, 2007, A conceptual framework for implementation fidelity, Implementation Science 2:40.
- S3: Bellg AJ, Borrelli B, Resnick B et al., 2004, Enhancing treatment fidelity in health behavior change studies: best practices and recommendations from the NIH Behavior Change Consortium, Health Psychology 23(5):443 to 451.
- S4: Smith MD and Maani CV, Norepinephrine, StatPearls, NCBI Bookshelf NBK537259, Treasure Island (FL): StatPearls Publishing; update year to confirm.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P017.

## 24. Known gaps and limitations
Release finding: as for Adherence BCSO:0400, no relation means "assessed against a specification"; BCSOR:008 has target is used. The why_needed draft [S1, high] is right that this class separates specified from delivered dose. The Tier 2 class Exposure monitoring BCSO:0599 would be the measurement process for the dose dimension (wanted link: BCSOR:010 sensed by BCSO:0599, Tier 2). The boundary with Adherence depends on who delivers; self-administration by a patient in hospital is a grey zone the profile must settle.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
