---
id: BCSO:0069
label: Adaptive burden
module: M05
parent: Quality
constraints: A08, A23, A54
predicates: P003
links:
  - BCSOR:028 BCSO:0191 | manifests as: burden shows up in biomarkers such as lactate and base deficit
  - BCSOR:025 BCSO:0074 | contributes to: accumulated burden brings decompensation closer
  - BCSOR:025 BCSO:0171 | contributes to: burden left after the stressor becomes recovery debt
  - BCSOR:095 BCSO:0277 | aggregated by: accumulating cost across organs and time needs a declared rule
---
# BCSO:0069 Adaptive burden

## 1. Identity
ID BCSO:0069, label Adaptive burden, module M05 Stress, Adaptation & Compensation, RC-3.0 parent Quality.
RC-3.0 definition: "Accumulated cost imposed by sustained or repeated adaptation or compensation."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality that accumulates: a stock of cost, integrated over time. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
- Control effort BCSO:0042: the instantaneous rate of regulatory work; burden is its accumulated cost.
- Load BCSO:0053: realized burden imposed by demand on a component now; adaptive burden is cost caused by the system's own response.
- Allostatic load BCSO:0070: the subclass for the chronic, multisystem biological construct of McEwen; acute haemorrhage burden belongs here, not there.
- Recovery debt BCSO:0171: what remains to be repaid after the stressor ends; burden contributes to it.
- Damage: burden can produce damage, but burden is the cost, not the lesion.

## 4. Necessary conditions
- A sustained or repeated adaptation or compensation.
- A cost attributable to that response (not to the stressor directly).
- Accumulation over a stated interval.

## 5. Required attributes
- `response_ref`, `cost_measures[]` with units, `interval`, `aggregation_rule` (A54), `ceiling` from profile, `time`.

## 6. Connections
- is_a Quality (release parent, upper level).
- manifests as (BCSOR:028) BCSO:0191 Biomarker: lactate and base deficit rise as vasoconstricted tissue runs an oxygen deficit.
- contributes to (BCSOR:025) BCSO:0074 Decompensation: the longer and harder compensation runs, the closer failure comes.
- contributes to (BCSOR:025) BCSO:0171 Recovery debt: oxygen debt and organ injury to be repaid after bleeding stops.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: summing gut, kidney and muscle costs into one burden needs a declared rule.
- Incoming: Stressor BCSO:0062, Adaptation BCSO:0064, Compensation BCSO:0065, Maladaptation BCSO:0075 and Control effort BCSO:0042 increase burden on it.

## 7. Domain profile bindings
Not warranted: adaptive burden is a general cost construct; specific markers such as lactate carry codes in their own records.

## 8. Physiological exemplar
In compensated haemorrhage, vasoconstriction keeps MAP up while splanchnic, renal and skin perfusion fall; tissues shift to anaerobic metabolism, accumulating an oxygen deficit, and lactate and base deficit rise [S1, high] [S2, moderate]. In animal haemorrhage models, the accumulated oxygen deficit predicted progression to irreversible shock [S3, moderate].

## 9. Failure and pathophysiology
High burden is how compensation turns into injury: gut ischaemia with barrier failure, acute kidney injury, and the reperfusion injury that follows resuscitation [S1, high]. Reasoning fails when stable pressure over time is read as stability, while burden keeps accumulating (A08).

## 10. Observables and measurement
Arterial lactate (mmol/L), base deficit (mmol/L), urine output (mL/kg/h), and duration of shock (min); none measures burden directly [S2, moderate] [S4, moderate].

## 11. Temporal behaviour
Monotone during sustained compensation; falls only after the deficit is corrected, and then with a lag (lactate clearance over hours) [S2, moderate].

## 12. Clinical reasoning use
Question: what has holding this pressure already cost, and is the cost still rising? Ignoring burden produces "normal pressure, rising lactate" errors. [authoring judgment]

## 13. Intervention and pharmacological evidence
Early haemorrhage control and blood-product resuscitation limit the duration of compensation and so the burden [Evidence: guideline] [S1, high]. Base-deficit categories correlate with transfusion need and mortality in trauma registry data [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
Thermal wear and maintenance debt accumulated by equipment run above rated load for long periods. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
B(t) = ∫_{t0}^{t} c(u(τ), x(τ)) dτ, with c a cost rate of the response; for oxygen debt, c = max(0, VO2_demand − VO2_actual) [S3, moderate]. BurdenAboveCeiling iff B(t) > B_max(Profile). [authoring judgment]

## 16. Parameters and ranges
- arterial lactate, upper normal | Lac | about 2 | mmol/L | [S2, moderate]
- base deficit, no shock category | BD | 2 or less | mmol/L | [S4, moderate]
- base deficit, severe shock category | BD | above 10 | mmol/L | [S4, moderate]

## 17. Computational realization
An accumulator per response, fed by cost markers through a declared aggregation rule. It supplies BurdenAboveCeiling to P003 StrainedCompensation [S5, high]. RT05 compares it with the profile ceiling; RT11 keeps an obligation open while burden is above the ceiling, even after pressure is normal (A23). [authoring judgment]

## 18. Predicate roles
- P003 StrainedCompensation(Z_t, Profile): this class supplies the BurdenAboveCeiling disjunct; P003 names BCSO:0069 in its release source [S5, high].
- P009 Recovered requires BurdenAcceptable, so burden is also an input there, though P009 does not name this class [S5, high].

## 19. Executable check
`burden(b)` requires cost measures, interval and aggregation rule. It refuses a burden value without a declared aggregation rule (A54) and refuses to compare burden to a ceiling not set by the profile.

## 20. Falsifier
If patients with higher accumulated lactate and base deficit at equal blood pressure did not have more organ injury or decompensation, those markers are not tracking adaptive burden.

## 21. Competency questions
- What has compensation cost so far, and is the cost still rising?
- Is burden above the profile ceiling even though output is in range?

## 22. Axiom bindings
- A08 Health beyond output: burden is material to any health claim.
- A23 Recovery burden test: recovery is not inferred while output is held by unacceptable burden.
- A54 Aggregation transparency: combining organ-level costs into one burden must state the rule.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter (chapter/page not verified); verified 2026-12-18.
- S2: Vincent JL and De Backer D, 2013, Circulatory shock, New England Journal of Medicine 369(18).
- S3: Crowell JW and Smith EE, 1964, Oxygen deficit and irreversible hemorrhagic shock, American Journal of Physiology 206(2):313 to 316, doi:10.1152/ajplegacy.1964.206.2.313; verified 2026-12-18.
- S4: Mutschler M et al., 2013, Renaissance of base deficit for the initial assessment of trauma patients: a base deficit-based classification for hypovolemic shock developed on data from 16,305 patients derived from the TraumaRegister DGU, Critical Care 17(2):R42.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P003, P009.

## 24. Known gaps and limitations
Lactate rises for reasons other than tissue hypoxia (adrenergic stimulation of glycolysis, reduced clearance), so it is a noisy burden marker. No validated, general burden ceiling exists.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
