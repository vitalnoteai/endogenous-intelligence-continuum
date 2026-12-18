---
id: BCSO:0226
label: Persistence
module: M14
parent: Quality
constraints: A02, A22, A47
predicates: P009
links:
  - BCSOR:070 BCSO:0222 | persists for: persistence is judged against a declared duration
  - BCSOR:018 BCSO:0230 | constrained by: persistence is assessed only within a defined interval
  - BCSOR:001 BCSO:0165 | part of: a recovery criterion includes a persistence requirement
  - BCSOR:001 BCSO:0166 | part of: a response criterion can require that the response is sustained
---
# BCSO:0226 Persistence

## 1. Identity
ID BCSO:0226, label Persistence, module M14 Temporal Semantics, RC-3.0 parent Quality.
RC-3.0 definition: "Extent to which a state, response, or relation remains present over a defined interval."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a state, response or relation, measured as an extent (fraction of time present, or present throughout yes or no) over an interval. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the bearer, the interval, the presence criterion and the extent. "Systolic pressure at or above 90 mmHg for 100 percent of the 60 minutes after the second unit" is one; "response lost within 15 minutes" is a low-persistence instance.
- Duration BCSO:0222: a length of time; persistence is the extent of presence within a given interval.
- Recovery horizon BCSO:0167: the interval over which recovery persistence is checked; persistence is what is checked.
- Stability BCSO:0043: a system's return toward an operating point after perturbation; persistence does not require any perturbation.
- Trend BCSO:0223: direction of change; a persistent state has a flat trend in its criterion.

## 4. Necessary conditions
- A bearer and a presence criterion.
- A defined interval.
- Evaluation over that interval; a single time point gives no persistence.

## 5. Required attributes
- `of_ref`, `criterion`, `interval`, `extent` (fraction 0 to 1, or throughout boolean), `max_gap` tolerated, `sampling_interval`, `missing_data_rule`.

## 6. Connections
- is_a Quality (release parent, upper level).
- persists for (BCSOR:070) BCSO:0222 Duration: the length the state must last.
- constrained by (BCSOR:018) BCSO:0230 Observation window: persistence beyond the window is unknown.
- part of (BCSOR:001) BCSO:0165 Recovery criterion: A22 requires a persistence horizon.
- part of (BCSOR:001) BCSO:0166 Response criterion: a fluid response counts only if sustained.

## 7. Domain profile bindings
Not warranted: persistence requirements are written into profile-specific criteria and no external code captures the neutral quality.

## 8. Physiological exemplar
Response to initial fluid resuscitation in haemorrhage is classified by persistence: rapid responders stay stable, transient responders improve and then deteriorate (indicating ongoing bleeding or inadequate resuscitation), and minimal or non-responders do not improve [S1, high]. The transient responder is the exemplar of low persistence with a normal first post-bolus reading.

## 9. Failure and pathophysiology
The main failure is calling a response or recovery from one reading. A second is a gap: intermittent sampling can miss a dip between readings, overstating persistence [authoring judgment]. In haemorrhage, apparent persistence of pressure can be bought with compensation that is not sustainable (A23), so persistence of output is not persistence of recovery [S1, high].

## 10. Observables and measurement
Fraction of samples, or of time, meeting the criterion over the interval; longest contiguous run; number of excursions. Continuous monitoring gives near-true extent; intermittent cuff pressures every 5 to 15 minutes give a lower-resolution estimate. [authoring judgment]

## 11. Temporal behaviour
Evaluated only at the end of its interval or as a running extent; a single excursion can reset a "throughout" criterion. [authoring judgment]

## 12. Clinical reasoning use
Question: did the improvement last? Transient response after a bolus mandates blood, surgical consultation and search for the bleeding source [S1, high]. The error from ignoring persistence is reading the first post-bolus pressure as stability.

## 13. Intervention and pharmacological evidence
A transient response to initial fluid in haemorrhage indicates ongoing loss and calls for blood products and definitive haemorrhage control rather than further crystalloid [Evidence: guideline] [S1, high].

## 14. Non-biological realization
A service health check requiring N consecutive passes over a window before declaring an incident resolved. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
p = (1 / |W|) ∫_W 1[c(x(t))] dt over interval W; "throughout" is p = 1 with no gap longer than g. With samples, p̂ = (number of samples meeting c) / n, and unobserved gaps longer than g make p UNKNOWN. [authoring judgment]

## 16. Parameters and ranges
Not warranted: persistence intervals and tolerated gaps are set by each response or recovery criterion, and no neutral value is supported.

## 17. Computational realization
A `Persistence` evaluation {of_ref, criterion, interval, extent, max_gap, missing_data_rule}. RT05 evaluates it and supplies the "throughout the declared persistence horizon" term of P009 Recovered; RT11 keeps recovery and response obligations open until it is evaluated. Gaps longer than max_gap give UNKNOWN (A12). [authoring judgment]

## 18. Predicate roles
- P009 Recovered(Z_[t:t+H], Profile) requires viability "throughout the declared persistence horizon" and RecoveryCriteriaMet; this class supplies the throughout test over H. P009's release source basis does not name this class; it is bound by the author because the term is otherwise unsupplied. P010 ApparentRecovery is the case where headline function normalises but this persistence test is FALSE or UNKNOWN.

## 19. Executable check
`validate_persistence(p)` requires a criterion, an interval, a sampling description and a missing-data rule. It refuses to return "persistent" from a single sample, refuses to treat an unobserved gap longer than max_gap as present, and returns UNKNOWN rather than TRUE when the interval is not yet complete.

## 20. Falsifier
If, in trauma cohorts, a single post-bolus reading classified patients needing haemorrhage control as accurately as the sustained-response classification, the record's claim that persistence is the decisive attribute would be wrong.

## 21. Competency questions
- Did the response or state remain present throughout the interval?
- Were there unobserved gaps long enough to hide an excursion?
- Is the patient a rapid, transient or non-responder?

## 22. Axiom bindings
- A02 State-time binding: persistence is defined only over a time interval.
- A22 Recovery persistence: recovery must reference a persistence horizon; this class evaluates it.
- A47 Recovery process/state distinction: a persistent recovered state is distinct from a recovery process still under way.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, response to initial fluid resuscitation (chapter/page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): P009 depends on a persistence test, yet its source basis (BCSO:0165, BCSO:0235, BCSO:0044) omits Persistence BCSO:0226; the binding here is authorial. The ATLS response categories are qualitative; profiles must set intervals and thresholds.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
