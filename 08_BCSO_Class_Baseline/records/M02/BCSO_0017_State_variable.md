---
id: BCSO:0017
label: State variable
module: M02
parent: Quality or information-bearing entity
constraints: A03, A12, A42, A43
predicates: none
links:
  - BCSOR:077 BCSO:0240 | has quantity kind: each variable has a quantity kind
  - BCSOR:079 BCSO:0242 | has unit: quantitative variables carry a unit
  - BCSOR:010 BCSO:0029 | sensed by: observable variables are acquired by a sensor
  - BCSOR:082 BCSO:0247 | has reference interval: interpretation uses a declared reference interval
---
# BCSO:0017 State variable

## 1. Identity
ID BCSO:0017, label State variable, module M02 Function & State, RC-3.0 parent Quality or information-bearing entity.
RC-3.0 definition: "A measurable, estimable, categorical, logical, or latent quantity used to characterize one aspect of system state for a declared analysis."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of the system (the actual blood volume) or an information-bearing entity standing for it (the estimate). The release parent deliberately covers both, which matters because the two can disagree (A03). [authoring judgment]

## 3. Scope and distinctions
- System state BCSO:0016: the whole configuration; a variable is one dimension.
- Regulated variable BCSO:0027: a state variable with a regulatory process acting on it; most variables are not regulated.
- Measurement record BCSO:0097: the result of measuring a variable, not the variable.
- Indicator BCSO:0099: a variable used as a sign of something else.

## 4. Necessary conditions
- Characterizes one aspect of state.
- Has a type: measurable, estimable, categorical, logical or latent.
- Declared for an analysis.

## 5. Required attributes
- `name`, `type`, `quantity_kind`, `unit` or declared unitless (A42), `observability` (observed, estimated, latent), `reference_interval` with its population (A45).

## 6. Connections
- is_a Quality or information-bearing entity (release parent, upper level).
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: arterial pressure is a pressure.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: mmHg.
- sensed by (BCSOR:010) BCSO:0029 Sensor: arterial pressure is sensed by carotid and aortic baroreceptors and by an arterial catheter.
- has reference interval (BCSOR:082) BCSO:0247 Reference interval: adult resting mean arterial pressure.

## 7. Domain profile bindings
Not warranted: State variable is the neutral class; individual clinical variables (heart rate, lactate) have LOINC codes, bound in the clinical domain profile.

## 8. Physiological exemplar
In haemorrhage: heart rate (beats/min, observed), mean arterial pressure (mmHg, observed), blood volume (mL, latent), cardiac output (L/min, estimated), lactate (mmol/L, measured), base deficit (mmol/L, measured) [S1, high].

## 9. Failure and pathophysiology
Variables fail as evidence when their meaning is assumed: pulse rate is blunted by beta blockers, so a normal heart rate does not exclude major loss [S1, high]. Treating a latent variable (blood volume) as if it were measured is a frequent modelling error. [authoring judgment]

## 10. Observables and measurement
Each variable names its observability. Heart rate: ECG or pulse oximetry, beats/min. Blood pressure: oscillometric cuff (less accurate at low pressures) or arterial line, mmHg. Lactate: blood gas analyser, mmol/L [S1, high] [S2, moderate].

## 11. Temporal behaviour
Variables differ in response speed after haemorrhage: heart rate within seconds, lactate over tens of minutes, haemoglobin over hours as refill dilutes it [S1, high].

## 12. Clinical reasoning use
Choosing which variables to trust depends on their speed and their confounders. Base deficit has been proposed as a better classifier of haemorrhagic shock than ATLS vital-sign classes [S3, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: drugs act on the quantities that variables describe, not on the variable class; specific drug effects belong to regulated variables and interventions.

## 14. Non-biological realization
Bus voltage or line flow in a power system; identity/reuse. [authoring judgment]

## 15. Mathematical representation
One coordinate x_i of the state vector, with a type, a domain (real interval, category set, Boolean) and a unit; latent variables are coordinates with no direct observation channel. [authoring judgment]

## 16. Parameters and ranges
- adult resting heart rate | HR | about 60 to 100 | beats/min | [S2, high]
- adult resting mean arterial pressure | MAP | about 70 to 100 | mmHg | [S2, high]
- arterial lactate, normal | Lac | below about 2 | mmol/L | [S4, high]

## 17. Computational realization
A typed `Variable` `{name, type, quantity_kind, unit, observability, reference_interval}`. RT04 enforces quantity kind and unit compatibility (A43); RT05 keeps observed values and the latent quantity separate (A03); missing values stay marked missing (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names State variable as a source; all Z_t predicates read variables, but through the System state BCSO:0016 they compose.

## 19. Executable check
`declare_variable(...)` requires type, quantity kind, unit (or declared unitless) and observability. It refuses arithmetic between variables of incompatible quantity kinds and refuses a latent variable presented as directly measured.

## 20. Falsifier
If a variable never changes across states that the analysis distinguishes, it is not characterizing the aspect of state it was declared for.

## 21. Competency questions
- Is this variable measured, estimated or latent?
- What confounds it in this patient?

## 22. Axiom bindings
- A03 Observation-state separation: the variable is not its measurement.
- A12 Uncertainty explicitness: missing values stay missing.
- A42 Measurement determinacy: quantity kind, unit and procedure are identified.
- A43 Unit compatibility: comparisons require compatible units.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock; page not verified; verified 2026-12-18.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapters 18 and 19 (regulation of arterial pressure); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S3: Mutschler M et al., 2013, Renaissance of base deficit for the initial assessment of trauma patients: a base deficit-based classification for hypovolemic shock developed on data from 16,305 patients derived from the TraumaRegister DGU, Critical Care 17(2):R42.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11).

## 24. Known gaps and limitations
The release parent joins a quality and its information-bearing proxy in one class; the runtime has to keep them apart even though the registry does not.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
