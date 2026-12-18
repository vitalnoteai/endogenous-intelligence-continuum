---
id: BCSO:0090
label: Progression
module: M06
parent: Process
constraints: A02, A12, A56
predicates: none
links:
  - BCSOR:072 BCSO:0223 | has trend: progression is a worsening trend in a dysfunction measure
  - BCSOR:073 BCSO:0224 | changes at rate: progression has a rate of worsening
  - BCSOR:037 BCSO:0126 | has severity: progression is movement up a severity scale
  - BCSOR:064 BCSO:0127 | maps to: in staged conditions progression is read as movement across stages
---
# BCSO:0090 Progression

## 1. Identity
ID BCSO:0090, label Progression, module M06 Dysfunction & Pathology, RC-3.0 parent Process.
RC-3.0 definition: "Sustained directional worsening or expansion of a dysfunctional process across time, structure, or severity, which may comprise one or more deterioration transitions but is not itself a single transition."
Development record. RC-3.0 definition controls.

## 2. Ontological category
A process: the worsening of another process or state over time. Parent Process fits, and RC-3.0 puts "sustained" and "not itself a single transition" in the definition, so the class cannot be satisfied by one state change. Progression is second-order: it is about the trajectory of a dysfunction. [authoring judgment]

## 3. Scope and distinctions
An instance names the dysfunction, the dimension of worsening (time, structure or severity), the measure, and a direction sustained across observations. Haemorrhage moving from ATLS class II to class III over 30 minutes; spread of organ dysfunction from one organ to several.
- Deterioration BCSO:0155: a transition to a worse state. The RC-3.0 definition states the boundary: progression is the sustained directional process and may comprise one or more deterioration transitions, but is not itself a single transition.
- Cascade BCSO:0091: propagation to downstream parts. Progression by structural expansion can be a cascade; progression by severity within one part is not.
- Decompensation BCSO:0074: a specific transition caused by compensation failing; it may mark a step in progression.
- Trend BCSO:0223: the pattern in a measure series; progression is the underlying process the trend is evidence for (A03).

## 4. Necessary conditions
- A named dysfunctional process or state.
- A declared dimension and measure of worsening.
- A sustained direction of worsening across at least two observations beyond measurement noise.

## 5. Required attributes
- `dysfunction_ref`, `dimension` (time, structure, severity), `measure_ref` with unit or scale, `rate`, `observations[]` with times (A02), `noise_bound`.

## 6. Connections
- is_a Process (release parent, BCSO:0014 in M02).
- has trend (BCSOR:072) BCSO:0223 Trend: rising lactate or shock index across serial measurements.
- changes at rate (BCSOR:073) BCSO:0224 Rate of change: for example lactate rising in mmol/L per hour.
- has severity (BCSOR:037) BCSO:0126 Severity: movement from ATLS class II to class III.
- maps to (BCSOR:064) BCSO:0127 Stage: mapping kind structural; staged diseases express progression as stage change.
- Incoming: Maintaining factor BCSO:0086 contributes to it.

## 7. Domain profile bindings
Not warranted: progression criteria are disease-specific (for example tumour response criteria), with no general code.

## 8. Physiological exemplar
Uncontrolled haemorrhage progresses through the ATLS classes: as loss exceeds about 30 percent, systolic pressure falls, heart rate and respiratory rate rise further, urine output falls and mental status worsens [S1, high]. A rising shock index tracks the worsening and is associated with increasing transfusion requirement [S2, moderate]. Heart rate alone is not a valid marker of progression: near 30 percent loss it can fall during the phase II sympathoinhibitory response while the circulation fails [S3, moderate].

## 9. Failure and pathophysiology
Progression accelerates when the dysfunction feeds its own causes (lethal triad) [S4, moderate]. Reasoning failures: reading a falling heart rate as improvement during progression to phase II [S3, moderate]; missing progression because single values stay within normal limits while the trend worsens [authoring judgment].

## 10. Observables and measurement
Serial measurement at declared intervals: blood pressure and heart rate together (shock index), lactate and base deficit (mmol/L), urine output (mL/kg/h), organ scores (SOFA points); the change must exceed measurement noise [S1, high] [S2, moderate].

## 11. Temporal behaviour
Directional over the observation window; rate may be constant, accelerating (positive feedback) or slowing. Haemorrhage progresses over minutes; chronic diseases over years. [authoring judgment]

## 12. Clinical reasoning use
Question: is the dysfunction getting worse, how fast, and is the treatment slowing it? Ignoring progression leads to decisions on a snapshot; it is the basis for escalating to surgery or massive transfusion [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: progression is slowed by treating its specific drivers, which belong to the specific dysfunction.

## 14. Non-biological realization
Capacity exhaustion spreading across a storage cluster as rebalancing load fills one node after another. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Progression of dysfunction D on measure m over [t0, t1]: sign-consistent worsening, (m(t_k+1) − m(t_k)) · s > ε for consecutive observations, where s is the direction of worsening and ε exceeds the measurement noise; rate r = dm/dt.

## 16. Parameters and ranges
- shock index band boundary above which transfusion need rises (bands 0.6, 1.0, 1.4) | SI | 1.0 | dimensionless | [S2, moderate]

## 17. Computational realization
A `Progression` process inferred by RT11 from a time series against a declared noise bound. RT11 treats a falling heart rate with a falling pressure or rising lactate as progression, not recovery; a missing observation leaves the progression status UNKNOWN (A12). [authoring judgment]

## 18. Predicate roles
No release predicate names Progression. A progressing dysfunction is a usual reason for P003 StrainedCompensation and precedes P004 Decompensated [S5, high]. [authoring judgment]

## 19. Executable check
A validator refuses a progression claim from a single observation, refuses one where the change is within declared measurement noise, and refuses to classify falling heart rate as improvement when pressure is falling or lactate rising.

## 20. Falsifier
If, under continued untreated conditions, serial measurements beyond noise show no directional worsening, the asserted progression is wrong.

## 21. Competency questions
- Is this dysfunction worsening, on which measure, and how fast?
- Is a change in one channel (heart rate) recovery or progression, given the other channels?
- Has treatment changed the rate of progression?

## 22. Axiom bindings
- A02 State-time binding: progression is only definable over time-indexed observations.
- A12 Uncertainty explicitness: missing observations leave progression UNKNOWN, not stable.
- A56 Regime awareness: progression can carry the system across tipping points where reversal does not retrace the path.

## 23. Source register
- S1: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter (chapter/page not verified); verified 2026-12-18.
- S2: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: Kashuk JL, Moore EE et al., 1982, Major abdominal vascular trauma: a unified approach, Journal of Trauma 22(8):672 to 679, doi:10.1097/00005373-198208000-00004, PMID 6980992; verified 2026-12-18.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P003 and P004.

## 24. Known gaps and limitations
RC-3.0 C062 added "sustained" and the clause on deterioration transitions to this definition, so the separation from Deterioration BCSO:0155 (M10) that this record had to argue for is now stated in the release. "Expansion across structure" still overlaps with Cascade BCSO:0091. The shock index value of 1.0 is one boundary of the Mutschler grouping (below 0.6, 0.6 to below 1.0, 1.0 to below 1.4, 1.4 and above), not a validated stand-alone threshold.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
