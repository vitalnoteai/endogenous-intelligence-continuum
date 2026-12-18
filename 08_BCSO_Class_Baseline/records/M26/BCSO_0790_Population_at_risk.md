---
id: BCSO:0790
label: Population at risk
module: M26
parent: BCSO:0777
constraints: A12, A37, A45, A53, A54
predicates: none
links:
  - BCSOR:118 BCSO:0001 | has member: the members are systems that could develop the outcome in the period
  - BCSOR:066 BCSO:0213 | the population at risk is bounded by its susceptibility criterion, its exclusions (existing cases, protected members) and its period
  - BCSOR:098 BCSO:0288 | the population at risk is defined relative to a named hazard or outcome
  - BCSOR:094 BCSO:0276 | the population at risk is a population-scale denominator, not a member property
---
# BCSO:0790 Population at risk

## 1. Identity
ID BCSO:0790, label Population at risk, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0777 Population. Tier 2.
Definition (RC-3.0 additions): "The members of a population susceptible to an outcome during a stated period."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A population defined by susceptibility to a named outcome over a period. Parent Population fits. In epidemiology the population at risk is the denominator for incidence: people who can develop the outcome, excluding those who already have it or cannot develop it [S1, high].

## 3. Scope and distinctions
An instance names the source population, the outcome, the susceptibility criterion, exclusions and the period. Examples: adult trauma patients admitted to ICU without venous thromboembolism at admission, for incident VTE over 30 days; women with a uterus, for uterine cancer; unvaccinated, never-infected children, for measles.
- Population BCSO:0777 (parent): any defined aggregate. Test: the population at risk removes members who cannot develop the outcome.
- Target population BCSO:0485: the population to which conclusions are meant to apply. Test: the population at risk is the denominator of an occurrence measure in a stated period.
- Subpopulation BCSO:0800: a part defined by a shared attribute. Test: the defining attribute here is susceptibility to the named outcome.
- Susceptibility BCSO:0779: the member's disposition. Test: the population at risk is the aggregate of susceptible members.

## 4. Necessary conditions
- A source population.
- A named outcome.
- Members susceptible to it (existing cases and protected or structurally ineligible members excluded).
- A stated period. Remove any one and the incidence denominator is undefined.

## 5. Required attributes
- `source_population_ref`, `outcome_ref` with case definition, `susceptibility_criterion`, `exclusions` (prevalent cases, protected, ineligible), `period`, `size_at_start`, `person_time`, `open_or_closed`, `time` (A02), `scale` (A53).

## 6. Connections
- is_a BCSO:0777 Population (RC-3.0 parent).
- has member (BCSOR:118) BCSO:0001 System: each ICU trauma patient free of VTE at entry.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: no VTE at admission, ICU stay, 30 days.
- has hazard (BCSOR:098) BCSO:0288 Hazard: the outcome's causal hazard, for example immobility and post-injury hypercoagulability.
- valid at scale (BCSOR:094) BCSO:0276 Scale: population.
- Incoming: Incidence BCSO:0787 is about it.

## 7. Domain profile bindings
FHIR profile: a Group resource with characteristic rules can carry the inclusion and exclusion criteria, as for Population BCSO:0777 [S2, moderate].

## 8. Physiological exemplar
For incident acute kidney injury after haemorrhagic shock, the population at risk is resuscitated shock patients without kidney injury at admission (and not on chronic dialysis); including patients on chronic dialysis would dilute the incidence because they cannot newly develop the outcome as defined [S1, high]. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning failures: using the whole population as denominator, which underestimates incidence; leaving existing cases in; ignoring protected members; and letting the population at risk shrink (cases, deaths, loss to follow-up) without switching to person-time [S1, high].

## 10. Observables and measurement
Count at start, person-time at risk accumulated by members until outcome, death, loss or end of period; susceptibility status from screening, serology or history [S1, high].

## 11. Temporal behaviour
In a closed cohort the population at risk shrinks as members become cases or leave; in an open population members enter and leave and person-time is the denominator [S1, high].

## 12. Clinical reasoning use
Question: who in this population could still develop this outcome in this period? It sets the denominator of every incidence and the scope of primary prevention; ignoring it misstates risk to patients [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: the population at risk is a denominator, not a treatment target; prevention acts on members' susceptibility or exposure, whose evidence belongs to those intervention classes.

## 14. Non-biological realization
The instances exposed and vulnerable to a fault class during a period: deployed agents running an unpatched library version, for incident exploit counts; patched instances are excluded. Mapping kind: identity/reuse (the denominator logic is domain-neutral); TM0. [authoring judgment]

## 15. Mathematical representation
Π_risk(T) = {s ∈ Π : Sus(s, outcome) = true and not case(s, t_0) and not protected(s, t_0)}. Person-time at risk PT = Σ_{s ∈ Π_risk} (min(t_case, t_exit, t_end) − t_entry). Incidence measures use |Π_risk(t_0)| or PT as denominator [S1, high].

## 16. Parameters and ranges
- person-time at risk | PT | Σ_s (min(t_case, t_exit, t_end) − t_entry) | person-time | [S1, high]

## 17. Computational realization
A `PopulationAtRisk` view over a population with susceptibility criterion, exclusions and period. RT04 (type and unit checker) checks that denominators are counts or person-time; RT05 (semantic validator) refuses an incidence whose denominator includes existing cases; RT06 (event-sourced state store) tracks entry and exit times. [authoring judgment]

## 18. Predicate roles
No predicate names Population at risk. An incidence or risk estimate whose denominator is not declared fails the scope element of P006 EvidenceSufficient [S3, high]. [authoring judgment]

## 19. Executable check
`validate_population_at_risk(p)` refuses one with no outcome or no period, refuses one that includes members who already have the outcome at entry, refuses one with no susceptibility criterion, and returns UNKNOWN susceptibility for members never tested rather than including or excluding them silently (A12).

## 20. Falsifier
If incidence computed over the population at risk predicted new cases in later periods no better than incidence computed over the whole population, defining the population at risk would add nothing.

## 21. Competency questions
- Who could develop this outcome in this period, and who is excluded and why?
- Is the denominator a count at start or person-time?
- How many members have unknown susceptibility?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unknown susceptibility is stated, not guessed.
- A37 Multi-scale consistency: membership in the population at risk is not a member's risk.
- A45 Reference contextuality: the source population and period are named.
- A53 Scale binding: population scale.
- A54 Aggregation transparency: the counting rule for person-time is explicit.

## 23. Source register
- S1: Rothman KJ, Greenland S and Lash TL, 2008, Modern Epidemiology, 3rd edition, Lippincott Williams and Wilkins; measures of occurrence, population at risk and person-time (page to confirm).
- S2: HL7 International, FHIR Release 4, Group resource, hl7.org/fhir/R4/group.html.
- S3: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006.

## 24. Known gaps and limitations
No relation links a population to the membership criterion that defines it (here susceptibility, BCSO:0779); the link to Boundary condition BCSO:0213 stands in. Wished relation: "defined by membership criterion" (population to disposition or attribute). BCSOR:098 has hazard is stretched from a system to a population. The definition says "susceptible to an outcome"; susceptibility (BCSO:0779) is defined relative to a hazard and a dysfunction, so the outcome must be read as the dysfunction.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
