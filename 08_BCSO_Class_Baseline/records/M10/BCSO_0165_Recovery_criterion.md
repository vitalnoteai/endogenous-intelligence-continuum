---
id: BCSO:0165
label: Recovery criterion
module: M10
parent: Information content entity
constraints: A22, A23, A34, A46, A47
predicates: P009
links:
  - BCSOR:066 BCSO:0167 | has boundary condition: a recovery criterion is defined only over a declared recovery horizon
  - BCSOR:007 BCSO:0017 | has state variable: the criterion names the state variables it tests
  - BCSOR:068 BCSO:0209 | valid in domain profile: each criterion is validated for a specific domain profile
  - BCSOR:031 BCSO:0109 | has provenance: the criterion records who set it, from what source and when
---
# BCSO:0165 Recovery criterion

## 1. Identity
ID BCSO:0165, label Recovery criterion, module M10 Response, Recovery & Prevention, RC-3.0 parent Information content entity.
RC-3.0 definition: "Defined condition used to determine whether recovery has been achieved for a stated function and horizon."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a rule over states, written in advance. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names a function, a set of conditions on state variables, and a horizon over which they must hold: for recovery from haemorrhagic shock, lactate below 2 mmol/L, base deficit normalized, no vasopressor, urine output above 0.5 mL/kg/h and stable haemoglobin without transfusion, all held for 24 hours.
- Response criterion BCSO:0166: judges response to an intervention, usually over a short window. A recovery criterion judges restoration of function over a recovery horizon. Test: is it about an intervention's effect or the system's restoration?
- Recovered state BCSO:0235: the state that satisfies this and other conditions. The criterion is the rule; the state is what meets it (A47).
- Outcome specification BCSO:0024: a target state in general; a recovery criterion is a test for one kind of outcome.
- Target range BCSO:0019: a range for one variable; a recovery criterion combines ranges with persistence and other conditions.

## 4. Necessary conditions
- A stated function to which recovery refers.
- Conditions that are computable from declared state variables.
- A horizon over which the conditions must hold (A22).

## 5. Required attributes
- `function_ref`, `conditions[]` (variable, comparator, threshold, unit), `horizon_ref`, `burden_condition` (A23), `residual_deficit_limit`, `profile_ref`, `version`, `author`, `source`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has boundary condition (BCSOR:066) BCSO:0167 Recovery horizon.
- has state variable (BCSOR:007) BCSO:0017 State variable: lactate, base deficit, MAP, urine output, haemoglobin.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: adult trauma critical care.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- Incoming: Recovery process BCSO:0157 and Recovered state BCSO:0235 meet it (BCSOR:050); Remission BCSO:0158 uses it for remission criteria.

## 7. Domain profile bindings
Not warranted: recovery criteria are authored per profile and per function, and no external terminology standard codes a criterion of recovery as such.

## 8. Physiological exemplar
Resuscitation endpoints in haemorrhagic shock go beyond pressure: the European trauma guideline recommends serial lactate or base deficit as markers of perfusion and shock [S1, high]. Lactate above 2 mmol/L is a widely used flag of persistent hypoperfusion [S2, high]; urine output below 0.5 mL/kg/h for 6 hours is a KDIGO criterion for acute kidney injury [S3, high]. A recovery criterion combines such markers with a persistence requirement. The specific combination in field 3 is [authoring judgment].

## 9. Failure and pathophysiology
Criteria fail when they test only headline output (pressure), allowing apparent recovery; when the horizon is shorter than the slowest relevant process; or when thresholds come from a different population (A45) [S1, high] [authoring judgment].

## 10. Observables and measurement
The criterion names variables, units and procedures; it is not itself measured. Its validity can be assessed by how well meeting it predicts sustained recovery [authoring judgment].

## 11. Temporal behaviour
Fixed before assessment and versioned. A change in criterion after outcomes are known is a new version with provenance, not an edit [authoring judgment].

## 12. Clinical reasoning use
Question: what exactly would count as recovered, for this function, over what period? Without explicit criteria, "recovered" means "looks better", which A22 forbids [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: a recovery criterion is a rule for judging outcomes, not a target of treatment; interventions are judged against it and recorded in their own records.

## 14. Non-biological realization
An incident-closure rule: error rate under 0.1 percent, latency under service-level objective, no manual intervention and backlog drained, held for 48 hours [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
C_rec = (f, Φ, H): function f, a conjunction Φ = ∧_i φ_i(x_i(t)) of conditions over state variables, and horizon H; satisfied on [t_0, t_0 + H] iff ∀t in the interval, Φ(x(t)) holds (or a declared fraction of samples, if the profile allows). [authoring judgment]

## 16. Parameters and ranges
- lactate flag of persistent hypoperfusion | Lac | above 2 | mmol/L | [S2, high]
- urine output below which oliguria meets a KDIGO AKI criterion | UO | below 0.5 for 6 h | mL/kg/h | [S3, high]
- persistence interval in the exemplar criterion | H | 24 | h | [authoring judgment]

## 17. Computational realization
A versioned `RecoveryCriterion` rule in the domain profile, resolved by RT03 (ontology and profile resolver) and evaluated by RT05 (semantic validator) over the state history held by RT06 (event-sourced state store). RT05 refuses criteria that reference undeclared variables or omit units, and evaluates P009's RecoveryCriteriaMet term from it [S4, high] [S5, high]. [authoring judgment]

## 18. Predicate roles
- P009 Recovered(Z_[t:t+H], Profile): this class supplies the RecoveryCriteriaMet conjunct and P009 names BCSO:0165 in its release source [S5, high]. The horizon H in P009 comes from the criterion's horizon.
- P010 ApparentRecovery reads P009, so the criterion is an indirect input [S5, high].

## 19. Executable check
`recovery_criterion(function, conditions, horizon)` refuses a criterion with no function, no horizon, a condition on an undeclared variable, a threshold without a unit, or a criterion composed only of headline output conditions when the profile requires reserve or burden conditions.

## 20. Falsifier
If patients meeting the criterion are as likely to deteriorate, be readmitted or recur within the next horizon as patients who did not meet it, the criterion does not identify recovery.

## 21. Competency questions
- What conditions, over what horizon, define recovery of this function?
- Which conditions are met and which are not?
- Is the criterion based on more than headline output?

## 22. Axiom bindings
- A22 Recovery persistence: the criterion names explicit conditions and a horizon.
- A23 Recovery burden test: the criterion includes a burden condition so that compensated output is not counted.
- A34 Semantic determinacy: units, value domains and comparators are explicit.
- A46 Outcome realization distinction: one criterion met does not imply global recovery.
- A47 Recovery process/state distinction: the criterion is distinct from the state that meets it.

## 23. Source register
- S1: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S2: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8).
- S3: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO Clinical Practice Guideline for Acute Kidney Injury, Kidney International Supplements 2(1):1 to 138.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009 and P010.

## 24. Known gaps and limitations
There is no agreed composite recovery criterion for haemorrhagic shock; the field 3 example is authoring judgment assembled from separately validated thresholds. The RC-2.2 core, carried into RC-3.0 has no remission-criterion class, so remission uses this class. The lactate threshold comes from the sepsis definition and is used only as a flag.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
