---
id: BCSO:0786
label: Facilitator
module: M26
parent: BCSO:0783
constraints: A07, A37, A45, A53
predicates: none
links:
  - BCSOR:025 BCSO:0025 | a facilitator contributes to the functional performance realized in the current environment
  - BCSOR:025 BCSO:0789 | a facilitator contributes to an agent's involvement in roles and situations
  - BCSOR:025 BCSO:0457 | facilitators such as services and assistive products contribute to access to needed service
  - BCSOR:080 BCSO:0243 | the extent of a facilitator is graded on the ICF facilitator qualifier scale (+0 to +4)
---
# BCSO:0786 Facilitator

## 1. Identity
ID BCSO:0786, label Facilitator, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0783 Contextual factor. Tier 2.
Definition (RC-3.0 additions): "A contextual factor whose presence or absence improves functioning or reduces disability."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A contextual factor considered in its positive direction of effect on a named function. Parent Contextual factor fits. The definition follows the ICF, which defines facilitators as factors in a person's environment that, through their absence or presence, improve functioning and reduce disability [S1, high]. Absence can facilitate, for example the absence of stigma. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the factor, the function improved and the extent. Examples: a prosthesis, a wheelchair, a supportive family, a vocational rehabilitation service, an employer's flexible hours [S1, high].
- Barrier BCSO:0782: the opposite direction for a named function.
- Compensation BCSO:0065: an internal process of the system offsetting a deficit. Test: a facilitator lies in the context and works whether or not the agent's own mechanisms change.
- Function substitution BCSO:0403: an external system performing a function the host cannot sustain (dialysis, ventilation). Test: a facilitator enables the agent to perform the function or role itself; substitution performs it instead. Some products are both (a ventilator at home lets a person work).
- Resource BCSO:0046: something consumed by a process. Test: a facilitator is judged by its effect on functioning, not by being consumed.

## 4. Necessary conditions
- A contextual factor, present or absent.
- A named function whose performance it improves.
- Improvement relative to performance without it. Remove the comparison and "facilitator" cannot be asserted.

## 5. Required attributes
- `agent_ref`, `factor_ref` (ICF e code), `presence`, `function_ref`, `extent_qualifier` (ICF +0 to +4), `dependency` (whether withdrawal would cause loss), `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0783 Contextual factor (RC-3.0 parent).
- contributes to (BCSOR:025) BCSO:0025 Functional performance: with a prosthesis the person walks 500 m.
- contributes to (BCSOR:025) BCSO:0789 Participation: modified duties allow return to work.
- contributes to (BCSOR:025) BCSO:0457 Access: transport services make outpatient rehabilitation reachable.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: the ICF +0 to +4 qualifier.
- Incoming: Accommodation BCSO:0780 adds facilitators.

## 7. Domain profile bindings
ICF profile: environmental factor e codes with the facilitator qualifier written after a plus sign (for example e120+3, substantial facilitator from personal mobility products) are a clean match [S1, high].

## 8. Physiological exemplar
After haemorrhagic shock and below-knee amputation, a fitted prosthesis (e120) and a physiotherapy service (e580, health services) are facilitators: with them the person walks independently, without them not at all, while the amputation is unchanged [S1, high]. [authoring judgment]

## 9. Failure and pathophysiology
Facilitators fail when withdrawn (device breaks, service ends, carer leaves), and function can collapse though the condition is stable. Reasoning failures: taking good performance with facilitators as recovery of capacity, and not planning for facilitator loss [S1, high]. [authoring judgment]

## 10. Observables and measurement
ICF facilitator qualifier per e code; performance with and without the facilitator on a named activity (for example timed walk with and without prosthesis) [S1, high].

## 11. Temporal behaviour
A facilitator's effect starts when it is supplied (immediately for a ramp, after training for a prosthesis) and lasts while it is present; it may wane as the agent's needs change. [authoring judgment]

## 12. Clinical reasoning use
Question: what supports allow this person to function, and what happens if they are withdrawn? Ignoring facilitators discharges a patient whose functioning depends on a service that ends at discharge [S2, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Provision of assistive products and support services is recommended as a core strategy to improve functioning and participation [Evidence: expert consensus] [S2, high]. No drug is a facilitator in the ICF sense; ICF codes drugs as products for personal consumption (e110) and a medication can be coded as a facilitator of function. [S1, moderate]

## 14. Non-biological realization
Tool access, retrieval augmentation, scaffolding prompts or a supportive operator workflow that raises an agent's realized task performance without changing its weights. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Facilitator c for agent a and function f: p(a, f, E with c) > p(a, f, E without c). Extent g_c = (p(a, f, E with c) − p(a, f, E without c)) / p_ref(f), mapped to the ICF facilitator bands. Dependency: the expected loss if c is withdrawn at time t equals g_c(t) [S1, high].

## 16. Parameters and ranges
- ICF facilitator qualifier range | q_fac | +0 to +4 | ordinal points | [S1, high]

## 17. Computational realization
A `Facilitator` record attached to an agent and function. RT05 (semantic validator) refuses a facilitator with no named function; RT11 (monitor) watches for facilitator withdrawal and raises an alert when functioning depends on it; RT08 (planner) uses facilitators as accommodation options. [authoring judgment]

## 18. Predicate roles
No predicate names Facilitator. A recovery judged while a facilitator is in place is a performance claim; P010 ApparentRecovery applies if capacity has not returned and the facilitator's continuation is not assured [S3, high]. [authoring judgment]

## 19. Executable check
`validate_facilitator(c)` refuses a facilitator with no named function, refuses a qualifier outside +0 to +4, refuses one recorded as part of the agent's health condition, and refuses reporting performance with facilitator as capacity.

## 20. Falsifier
If performance of the named function did not change when a factor coded as a facilitator was withdrawn, the coding would be wrong.

## 21. Competency questions
- Which supports does this person's functioning depend on?
- How much does performance fall if a facilitator is withdrawn?
- Which facilitators could be added?

## 22. Axiom bindings
- A07 Compensation distinction: facilitated performance does not show restored capacity.
- A37 Multi-scale consistency: a societal facilitator (a benefit policy) reaches an individual through a declared path.
- A45 Reference contextuality: the comparison without the facilitator is declared.
- A53 Scale binding: the facilitator's scale is stated.

## 23. Source register
- S1: World Health Organization, 2001, International Classification of Functioning, Disability and Health (ICF), Geneva: WHO; environmental factors, definitions of barriers and facilitators, qualifiers, e1 products and technology (page to confirm).
- S2: World Health Organization and World Bank, 2011, World Report on Disability, Geneva: WHO.
- S3: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P010.

## 24. Known gaps and limitations
As for Barrier BCSO:0782: the ICF restricts facilitators to environmental factors, the release parent admits personal facilitators too. BCSOR:080 has scale is stretched to a qualifier. The class has no attribute for dependency risk beyond the record field; a relation "depends on facilitator" would let the monitor reason about withdrawal. Wished relation: "improves / improved by" between a contextual factor and the function.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
