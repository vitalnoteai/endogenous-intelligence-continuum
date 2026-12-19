---
id: BCSO:0088
label: Acute failure
module: M06
parent: Failure mode
constraints: A02, A56
predicates: none
links:
  - BCSOR:069 BCSO:0220 | starts at: an acute failure has a datable onset
  - BCSOR:073 BCSO:0224 | changes at rate: acute failure is defined by a fast rate of change against the system timescale
  - BCSOR:044 BCSO:0089 | precedes: an acute failure may precede a chronic failure, as acute kidney injury may precede chronic kidney disease
---
# BCSO:0088 Acute failure

## 1. Identity
ID BCSO:0088, label Acute failure, module M06 Dysfunction & Pathology, RC-3.0 parent Failure mode.
RC-3.0 definition: "A failure mode in which onset is rapid relative to the modeled system timescale."
Development record. RC-3.0 definition controls.

## 2. Ontological category
An information content entity, by inheritance from Failure mode BCSO:0079: the manner of failing distinguished by onset fast relative to the declared system timescale. RC-3.0 states this in the definition, so the class is the mode and the fast-onset failure in a particular patient or item is an occurrence that the mode describes, asserted of that item. [authoring judgment]

## 3. Scope and distinctions
An instance names the failure, its onset time, and the system timescale against which "rapid" is judged. Massive haemorrhage over minutes against a circulatory timescale of minutes; acute kidney injury over hours to days against a renal timescale of days.
- Chronic failure BCSO:0089: persistent over a domain-defined interval. Acute is about onset speed, chronic about persistence; an acute-on-chronic failure is both.
- Latent failure BCSO:0087: hidden. A latent failure can become acute when exposed.
- Decompensation BCSO:0074: a specific transition (failure of compensation), often acute but defined by mechanism.
- Deterioration BCSO:0155: any worsening, at any speed.

## 4. Necessary conditions
- A failure of a requirement or function.
- A declared system timescale.
- Onset faster than that timescale by a declared criterion.

## 5. Required attributes
- `failure_ref`, `onset_time` (A02), `onset_duration`, `system_timescale`, `criterion` (for example a KDIGO time window), `baseline_ref`.

## 6. Connections
- is_a Failure mode (release parent, BCSO:0079 in this module).
- starts at (BCSOR:069) BCSO:0220 Onset: the time the failure began.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change: for example a creatinine rise of at least 0.3 mg/dL within 48 hours.
- precedes (BCSOR:044) BCSO:0089 Chronic failure: acute kidney injury after haemorrhagic shock may be followed by chronic kidney disease.

## 7. Domain profile bindings
In a renal profile, acute kidney injury aligns with the KDIGO 2012 definition [S1, high]. No general code exists for acute failure as a class. [authoring judgment]

## 8. Physiological exemplar
Acute haemorrhage: loss of more than 30 percent of blood volume within minutes to hours overwhelms compensation and produces hypotension (ATLS class III and IV) [S2, high]. Shock-associated acute kidney injury: KDIGO defines AKI as a serum creatinine rise of at least 0.3 mg/dL within 48 hours, or to at least 1.5 times baseline within 7 days, or urine output below 0.5 mL/kg/h for 6 hours [S1, high].

## 9. Failure and pathophysiology
Acute failures leave little time for adaptation, so compensation must carry the load and can saturate [S2, high]. Reasoning failures: judging "acute" without a declared timescale; using a lagging marker (creatinine) as if it tracked the injury in real time [S1, high].

## 10. Observables and measurement
Rate of change of the defining variable over a window: haemoglobin, blood pressure, creatinine (mg/dL or µmol/L), urine output (mL/kg/h); needs a baseline and time stamps [S1, high].

## 11. Temporal behaviour
Onset is fast relative to the system timescale by definition; the same absolute speed is acute for one system and slow for another. [authoring judgment]

## 12. Clinical reasoning use
Question: did this failure start recently and quickly enough that the system has not adapted, so that urgent reversal is possible? Ignoring the class mistakes an acute, reversible failure for an established chronic one, or misses the urgency [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: acute failure is a temporal qualifier, and intervention evidence belongs to each specific failure.

## 14. Non-biological realization
Sudden loss of a power feeder, judged against the grid's seconds-scale frequency dynamics. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Acute(f) ≡ (t_full − t_onset) < k · τ_sys, where τ_sys is the declared system time constant and k a profile constant; equivalently |dy/dt| > θ over the onset window.

## 16. Parameters and ranges
- KDIGO AKI creatinine rise | ΔSCr_48h | at least 0.3 | mg/dL within 48 h | [S1, high]
- KDIGO AKI relative creatinine rise | SCr ratio | at least 1.5 times baseline | ratio within 7 days | [S1, high]
- KDIGO AKI urine output | UO | below 0.5 for 6 h | mL/kg/h | [S1, high]

## 17. Computational realization
A temporal qualifier on a failure assertion, computed by RT11 from onset time, baseline and the declared system timescale. RT05 refuses "acute" without a timescale or baseline. [authoring judgment]

## 18. Predicate roles
No release predicate names Acute failure. Acute failures are typical triggers of P004 Decompensated transitions [S3, high]. [authoring judgment]

## 19. Executable check
A validator refuses an acute-failure label with no onset time, no baseline or no declared system timescale, and refuses an AKI label when the creatinine change falls outside the declared window.

## 20. Falsifier
If a failure labelled acute shows, on review of earlier data, the same deviation present for longer than the declared timescale, the onset claim and the label are wrong.

## 21. Competency questions
- When did this failure start, and how fast relative to the system timescale?
- Is there a chronic failure underneath (acute on chronic)?
- What baseline is the change measured from?

## 22. Axiom bindings
- A02 State-time binding: acute failure needs an onset time and window.
- A56 Regime awareness: an acute failure can cross a tipping point after which the system does not return along the same path.

## 23. Source register
- S1: KDIGO Acute Kidney Injury Work Group, 2012, KDIGO clinical practice guideline for acute kidney injury, Kidney International Supplements 2(1).
- S2: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter (chapter/page not verified); verified 2026-12-18.
- S3: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P004.

## 24. Known gaps and limitations
RC-3.0 C032 reworded this definition as "a failure mode in which" onset is rapid, so the class no longer describes an occurrence under an information-entity parent; the same rewording was applied to the sibling modes under Failure mode BCSO:0079. The "modeled system timescale" must still be declared by each profile; the release gives no default.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
