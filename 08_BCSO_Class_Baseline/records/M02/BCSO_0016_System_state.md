---
id: BCSO:0016
label: System state
module: M02
parent: Dependent continuant
constraints: A02, A03, A12
predicates: none
links:
  - BCSOR:007 BCSO:0017 | has state variable: a state is characterized by state variables
  - BCSOR:018 BCSO:0020 | constrained by: a state is judged against the viability envelope
  - BCSOR:072 BCSO:0022 | has trend: a sequence of states forms a trajectory
  - BCSOR:011 BCSO:0030 | estimated by: latent state is inferred by an estimator
---
# BCSO:0016 System state

## 1. Identity
ID BCSO:0016, label System state, module M02 Function & State, RC-3.0 parent Dependent continuant.
RC-3.0 definition: "A time-indexed configuration of relevant system variables and relations sufficient for a declared analysis."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A dependent continuant: it exists only as the configuration of a particular system at a time. Parent Dependent continuant fits. [authoring judgment]

## 3. Scope and distinctions
- State variable BCSO:0017: one dimension of the state.
- Operating point BCSO:0021: a state used as a reference for evaluation.
- Observation record BCSO:0096: what was measured, which is not the state itself (A03).
- Target state BCSO:0018: a desired region, not the actual state.

## 4. Necessary conditions
- Time indexed. Without a time it is incomplete (A02).
- Sufficient for the declared analysis: enough variables that the analysis can proceed.

## 5. Required attributes
- `system_ref`, `time`, `variables{name: value, uncertainty, source}`, `missing[]` listing unknown variables explicitly (A12).

## 6. Connections
- is_a Dependent continuant (release parent, upper level).
- has state variable (BCSOR:007) BCSO:0017 State variable: heart rate, blood pressure, blood volume, lactate.
- constrained by (BCSOR:018) BCSO:0020 Viability envelope: the state is judged against viable bounds.
- has trend (BCSOR:072) BCSO:0022 Trajectory: successive states form a trajectory.
- estimated by (BCSOR:011) BCSO:0030 Estimator: blood volume is latent and must be estimated.

## 7. Domain profile bindings
Not warranted: a system state is a configuration specific to one analysis, not a codable concept; its individual variables are coded in domain profiles.

## 8. Physiological exemplar
A haemorrhage state at time t: estimated loss 1.0 L in a 70 kg adult (about 20 percent of blood volume), heart rate 115/min, systolic pressure 112 mmHg, respiratory rate 22/min, lactate 3.1 mmol/L. This pattern corresponds to ATLS class II, where systolic pressure is still normal [S1, high] [authoring judgment].

## 9. Failure and pathophysiology
The reasoning failure is collapsing state into its observed variables: a normal systolic pressure in class II haemorrhage is part of a compensated state, not evidence of a normal one [S1, high] [S2, high].

## 10. Observables and measurement
State is reconstructed from observations, never observed whole (A03). Some variables are measured directly (heart rate), some estimated (blood volume, cardiac output), and some unknown, which must be recorded as missing rather than normal (A12). [authoring judgment]

## 11. Temporal behaviour
A state is a snapshot; its rate of change is recorded through Trajectory BCSO:0022 and the M14 temporal classes. [authoring judgment]

## 12. Clinical reasoning use
Writing the state out in full, including what is unknown, prevents anchoring on one reassuring number. "Pressure normal, heart rate up, lactate up, volume lost unknown" reads as compensated shock; "pressure normal" alone does not. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: state is what interventions change, but no intervention acts on "state" as a class; interventions target specific variables and processes.

## 14. Non-biological realization
The state estimate of a power system: bus voltages and angles at a timestamp, produced by a state estimator from SCADA measurements [S3, moderate]. Mapping kind: identity/reuse.

## 15. Mathematical representation
A vector x(t) ∈ R^n (plus categorical and logical components) with an uncertainty representation, for example a mean and covariance. In the runtime this is the X_t component of Z_t [S4, high].

## 16. Parameters and ranges
Not warranted: a state has no parameters of its own; its variables carry values and ranges in their own records.

## 17. Computational realization
The `X_t` slot of the runtime state Z_t, per the Sigma-to-Z crosswalk row Σ.X [S4, high]. RT06 stores each state as a time-stamped, versioned event; RT05 refuses a state without a time stamp and refuses to read a missing variable as normal (A12); RT07 adapters write estimates into it as evidence, never as authority. [authoring judgment]

## 18. Predicate roles
Every release predicate that takes Z_t reads the state X_t inside it: P001 Viable, P002 Compensated, P003 StrainedCompensation, P004 Decompensated and P009 Recovered all evaluate conditions on it [S5, high]. No predicate outputs a state; predicates output truth values about it.

## 19. Executable check
`validate_state(x)` requires a system reference and a timestamp and an explicit status (measured, estimated, missing) for each variable. It refuses an untimed state or a variable with no status.

## 20. Falsifier
If two patients with the same recorded state diverge in a way the analysis is supposed to predict, the state was not sufficient for the declared analysis and is missing a variable.

## 21. Competency questions
- What is the system's state now, and which parts of it are unknown?
- Is this state inside the viability envelope?

## 22. Axiom bindings
- A02 State-time binding: every state is time indexed.
- A03 Observation-state separation: observations are not the state.
- A12 Uncertainty explicitness: missing and uncertain components are not silently normal.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock, classification of haemorrhage (Table 3-1); page not verified; verified 2026-12-18.
- S2: Convertino VA, Koons NJ and Suresh MR, 2021, Physiology of human hemorrhage and compensation, Comprehensive Physiology 11:1531 to 1574, doi:10.1002/cphy.c200016; verified 2026-12-18.
- S3: Abur A and Exposito AG, 2004, Power System State Estimation: Theory and Implementation, Marcel Dekker.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, Sigma_to_Z_crosswalk_v2.2.csv, row Σ.X.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv.

## 24. Known gaps and limitations
"Sufficient for a declared analysis" has no test in the RC-2.2 core, carried into RC-3.0; the falsifier in field 20 is the only operational check.
Source check 2026-12-18: Convertino et al. 2021: PubMed lists issue 1 and the publisher issue 2, so it is cited by volume and pages, 11:1531-1574 (doi:10.1002/cphy.c200016).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
