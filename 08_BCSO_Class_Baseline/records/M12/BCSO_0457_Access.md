---
id: BCSO:0457
label: Access
module: M12
parent: Quality
constraints: A06, A37, A52
predicates: none
links:
  - BCSOR:117 BCSO:0447 | quality of: access inheres in a principal's relation to a needed service
  - BCSOR:113 BCSO:0052 | defined against: access is measured against the need or demand for the service
  - BCSOR:018 BCSO:0200 | constrained by: coverage rules set the affordability dimension
  - BCSOR:111 BCSO:0782 | inhibited by: barriers (distance, cost, language, opening hours) reduce access
  - BCSOR:025 BCSO:0788 | contributes to: unequal access is one contributor to outcome disparities
---
# BCSO:0457 Access

## 1. Identity
ID BCSO:0457, label Access, module M12 Healthcare Lifecycle, release parent Quality (upper level).
Definition: "Degree to which a principal can obtain needed service, spanning availability, accessibility, accommodation, affordability and acceptability."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A relational quality: it depends on both the principal and the service system, not on either alone. Parent Quality fits with that caveat. [authoring judgment]

## 3. Scope and distinctions
An instance names the principal (person or population), the needed service, the five dimensions with their evidence, and the time. The five dimensions are those of Penchansky and Thomas: availability (supply relative to need), accessibility (location and travel), accommodation (organization: hours, appointments), affordability (price relative to means and coverage) and acceptability (fit between provider and client characteristics) [S1, high].
- Level of care BCSO:0460: the tier of service; access is whether the principal can obtain it.
- Equity BCSO:0451: a principle about fair distribution; access is a measurable quality on which equity judgements draw.
- Capacity BCSO:0048 and Available capacity BCSO:0049: supply-side; access needs supply and the principal's ability to reach and use it.

## 4. Necessary conditions
- A principal with a need for a service.
- A service that exists somewhere in the system.
- An assessment of at least one dimension; access is not one number.

## 5. Required attributes
- `principal_ref`, `service_ref`, `dimensions` (each with value and evidence), `need_ref`, `time` (A02), `scale` (individual or population, A37).

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0447 Principal.
- defined against (BCSOR:113) BCSO:0052 Demand: availability is supply relative to need [S1, high].
- constrained by (BCSOR:018) BCSO:0200 Coverage rule: affordability.
- inhibited by (BCSOR:111) BCSO:0782 Barrier.
- contributes to (BCSOR:025) BCSO:0788 Outcome disparity [S2, moderate].

## 7. Domain profile bindings
Not warranted: access is measured by profile-specific indicators (travel time, waiting time, insurance status) with no single external code for the quality.

## 8. Physiological exemplar
Severely injured patients treated at level I trauma centres had lower one-year mortality than those treated at non-trauma centres in a large US cohort [S3, moderate], so geographic accessibility to a trauma centre bears directly on haemorrhage outcomes. Access here is time to definitive haemorrhage control, not merely the existence of a trauma centre in the region [authoring judgment].

## 9. Failure and pathophysiology
Any one dimension can fail while others hold: a nearby hospital without surgical capability (availability), a capable centre too far away (accessibility), a clinic closed at night (accommodation), uninsured care (affordability), a service that patients distrust (acceptability) [S1, high] [S2, moderate].

## 10. Observables and measurement
Travel time to service, provider-to-population ratios, waiting times, out-of-pocket costs, coverage status, utilization relative to need, patient-reported barriers [S2, moderate].

## 11. Temporal behaviour
Access varies by hour (night-time cover), season and policy change; for time-critical conditions it is a race against a physiological clock [authoring judgment].

## 12. Clinical reasoning use
Question: can this principal actually obtain the service the care plan assumes? Ignoring access produces plans that cannot be carried out and reads non-attendance as non-adherence [S2, moderate].

## 13. Intervention and pharmacological evidence
Regionalized trauma systems route severely injured patients to trauma centres, associated with lower mortality [Evidence: observational] [S3, moderate].

## 14. Non-biological realization
Availability and reachability of a service for users or agents: uptime, network reach, authentication burden, rate limits and pricing. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Access(p, s, t) = (Av, Ac, Am, Af, Aa), a vector of dimension scores, each with evidence and a profile scale; any scalar summary needs a declared aggregation rule (A54) and value weights (A52) [S1, high] [authoring judgment].

## 16. Parameters and ranges
Not warranted: access has no universal numeric scale; travel-time or waiting-time thresholds are set by each profile and service.

## 17. Computational realization
An `Access` assessment attached to a principal and a service, holding the five dimension scores and evidence. RT08 (planner) checks access before proposing a service in a care plan; RT11 flags a plan step whose access dimension is failing. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. Access enters P007 ActionAdmissible through Resources(a, Z_t): an action needing an unreachable service is not admissible. [authoring judgment]

## 19. Executable check
`access(principal, service)` returns the dimension vector. It refuses a single scalar access score without a declared aggregation rule, and refuses to mark access adequate when any dimension the profile marks critical is failing.

## 20. Falsifier
If principals rated as having access on all five dimensions obtained the service no more often than those rated without access, the dimension measures would be invalid for that setting.

## 21. Competency questions
- Can this principal obtain the service the plan requires, and in time?
- Which access dimension is failing?
- Is non-attendance a barrier problem rather than non-adherence?

## 22. Axiom bindings
- A06 Reserve contextuality: access, like reserve, is relative to need, accessibility and time.
- A37 Multi-scale consistency: population access does not project to an individual without a rule.
- A52 Value plurality: weighting the dimensions is a value judgement.

## 23. Source register
- S1: Penchansky R and Thomas JW, 1981, The concept of access: definition and relationship to consumer satisfaction, Medical Care 19(2):127 to 140, doi:10.1097/00005650-198102000-00001.
- S2: Levesque JF, Harris MF and Russell G, 2013, Patient-centred access to health care: conceptualising access at the interface of health systems and populations, International Journal for Equity in Health 12:18, doi:10.1186/1475-9276-12-18.
- S3: MacKenzie EJ, Rivara FP, Jurkovich GJ et al., 2006, A national evaluation of the effect of trauma-center care on mortality, New England Journal of Medicine 354(4):366 to 378, doi:10.1056/NEJMsa052049.

## 24. Known gaps and limitations
Release finding: the definition fixes the five Penchansky-Thomas dimensions; Levesque and colleagues add the principal's abilities (to perceive, seek, reach, pay, engage) [S2, moderate], which the definition's "degree to which a principal can obtain" covers only implicitly. The why_needed claim that access is the "entry point of the whole lifecycle" is fair. The parent Quality is right for a relational property but no relational-quality class exists.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
