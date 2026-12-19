---
id: BCSO:0167
label: Recovery horizon
module: M10
parent: Temporal specification
constraints: A02, A22, A34
predicates: none
links:
  - BCSOR:069 BCSO:0220 | starts at: the horizon is anchored to a declared onset such as haemorrhage control
  - BCSOR:018 BCSO:0228 | constrained by: the horizon must be long relative to the time constants of the processes it judges
  - BCSOR:068 BCSO:0209 | valid in domain profile: horizon lengths are set and validated per domain profile
---
# BCSO:0167 Recovery horizon

## 1. Identity
ID BCSO:0167, label Recovery horizon, module M10 Response, Recovery & Prevention, RC-3.0 parent Temporal specification.
RC-3.0 definition: "Time interval over which recovery or stability must be demonstrated; it is the outcome horizon that applies when the evaluated outcome is a recovery or stability criterion."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact specifying an interval: an anchor and a length. Parent Temporal specification fits; under the RC-3.0 definition the class is not a separate kind of interval but the outcome horizon restricted to recovery and stability criteria, so it carries the same structure as Outcome horizon BCSO:0232 with a narrower use. [authoring judgment]

## 3. Scope and distinctions
An instance has an anchor event and a length, and is tied to a function and a criterion: "24 hours from haemorrhage control, for haemodynamic and perfusion recovery", or "90 days from injury, for kidney function".
- Outcome horizon BCSO:0232: the interval over which any outcome is assessed. The RC-3.0 definition makes Recovery horizon that same horizon when the evaluated outcome is a recovery or stability criterion, so the two are not alternatives: anything true of an outcome horizon holds here. Test: is the criterion being judged a recovery or stability criterion? If it is not, the class is Outcome horizon.
- Decision horizon BCSO:0231: the interval a decision looks ahead; may be shorter.
- Observation window BCSO:0230: when observations are taken; may be inside the horizon.
- Duration BCSO:0222: a length without anchor or purpose.

## 4. Necessary conditions
- An anchor event or time.
- A length (or end condition).
- A stated function or criterion it serves.

## 5. Required attributes
- `anchor_ref`, `length` with unit, `function_ref`, `criterion_ref`, `rationale` (time constants it covers), `profile_ref`.

## 6. Connections
- is_a Temporal specification (release parent, upper level).
- starts at (BCSOR:069) BCSO:0220 Onset: anchored at haemostasis or end of resuscitation.
- constrained by (BCSOR:018) BCSO:0228 Time constant: plasma refill over days and red cell restoration over weeks set minimum horizons.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile.
- Incoming: Recovery reserve BCSO:0051 and Recovery process BCSO:0157 are constrained by it; Recovery criterion BCSO:0165 has it as boundary condition; Recovered state BCSO:0235 persists for it.

## 7. Domain profile bindings
Not warranted: a recovery horizon is a profile-specific temporal parameter, and external standards code durations generically rather than recovery horizons.

## 8. Physiological exemplar
After haemorrhage, the processes to be judged run on different time scales: lactate clearance over hours, plasma volume over one to three days, red cell mass over weeks [S1, high]. In kidney injury, KDIGO uses 7 days to bound acute kidney injury and 90 days to separate acute kidney disease from chronic kidney disease, which acts as a horizon for renal recovery [S2, high].

## 9. Failure and pathophysiology
Too short a horizon counts transient normalization as recovery (apparent recovery); too long a horizon delays appropriate step-down and conflates recovery with later, unrelated events [authoring judgment]. A horizon shorter than the slowest time constant in the criterion cannot demonstrate recovery of that process [S1, high].

## 10. Observables and measurement
Not measured; it is specified. Its adequacy is checked against the time constants of the variables in the criterion [S1, high].

## 11. Temporal behaviour
Fixed at declaration and versioned; a horizon extended after the outcome is known is a new version with provenance [authoring judgment].

## 12. Clinical reasoning use
Question: how long must things stay right before we call it recovery? Ignoring it allows recovery to be declared at the first normal reading [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: a recovery horizon is a temporal specification and is not itself the target of any intervention or drug.

## 14. Non-biological realization
A 48-hour soak period after an incident fix, during which all service-level objectives must hold before the incident is closed [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
H = (t_anchor, L): the interval [t_anchor, t_anchor + L], with the adequacy condition L ≥ k·max_i τ_i over the time constants τ_i of the processes in the criterion, k a profile factor (often 3 to 5 time constants for a first-order process to settle within a few percent). [authoring judgment]

## 16. Parameters and ranges
- KDIGO interval bounding acute kidney injury | T_AKI | 7 | days | [S2, high]
- KDIGO interval separating acute kidney disease from CKD | T_AKD | 90 | days | [S2, high]
- red cell mass restoration time after haemorrhage | T_rbc | about 3 to 6 | weeks | [S1, high]

## 17. Computational realization
A `RecoveryHorizon` value in the profile, resolved by RT03 (ontology and profile resolver). RT05 (semantic validator) refuses a recovery claim whose horizon has not elapsed and refuses a horizon shorter than the slowest declared time constant in the criterion; RT11 (monitor) schedules assessment at the horizon [S3, high]. [authoring judgment]

## 18. Predicate roles
No release predicate names Recovery horizon in its source basis. It supplies H in P009 Recovered(Z_[t:t+H], Profile) and P005 ReserveAdequate(Z_t, H, Profile) when H is a recovery horizon [S4, high]. [authoring judgment]

## 19. Executable check
`recovery_horizon(anchor, length, criterion)` refuses a horizon with no anchor, no unit, or a length shorter than the slowest time constant declared for the criterion's variables.

## 20. Falsifier
If recovery declared at the end of this horizon is followed by relapse or deterioration as often as recovery declared at a much shorter horizon, the horizon is not adding protection against apparent recovery.

## 21. Competency questions
- From what anchor, and for how long, must recovery be shown?
- Is the horizon long enough for the slowest process in the criterion?
- Has the horizon elapsed?

## 22. Axiom bindings
- A02 State-time binding: recovery claims are indexed to an interval.
- A22 Recovery persistence: recovery references a persistence horizon.
- A34 Semantic determinacy: the horizon has an anchor, unit and length.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Philadelphia: Elsevier; chapter/page not verified; verified 2026-12-18.
- S2: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO Clinical Practice Guideline for Acute Kidney Injury, Kidney International Supplements 2(1):1 to 138.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P005 and P009.

## 24. Known gaps and limitations
RC-3.0 C081 stated the relation to Outcome horizon BCSO:0232 in the definition, so the overlap between the two siblings is no longer left to this record; no BCSOR relation in the release expresses that restriction, so it is carried by the definition alone. The definition still covers "recovery or stability", so the same class serves Stabilized state BCSO:0156 intervals, which may need shorter horizons. The 3-to-5 time-constant rule is authoring judgment. The KDIGO acute kidney disease interval is cited here to the 2012 guideline (S2); later KDIGO consensus work also uses it, and the exact table and page in the guideline are not verified.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
