---
id: BCSO:0191
label: Biomarker
module: M12
parent: Indicator
constraints: A03, A15, A42, A45
predicates: none
links:
  - BCSOR:079 BCSO:0242 | has unit: a quantitative biomarker carries a declared unit
  - BCSOR:082 BCSO:0247 | has reference interval: values are interpreted against a declared reference region
  - BCSOR:081 BCSO:0245 | has measurement uncertainty: assay imprecision travels with the value
  - BCSOR:029 BCSO:0113 | evidence for: a biomarker supports or weakens a hypothesis about state or process
  - BCSOR:072 BCSO:0223 | has trend: serial values form a trend such as lactate clearance
  - BCSOR:066 BCSO:0213 | has boundary condition: a biomarker is valid only within its declared context of use
---
# BCSO:0191 Biomarker

## 1. Identity
ID BCSO:0191, label Biomarker, module M12 Healthcare Lifecycle, RC-3.0 parent Indicator.
RC-3.0 definition: "Measured characteristic used as an indicator of biological state, pathogenic process, exposure, or response."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information-bearing indicator: a measured characteristic given an indicating role. Parent Indicator fits; the role, not the molecule, makes it a biomarker. [authoring judgment]

## 3. Scope and distinctions
An instance needs a measured characteristic, a declared target it indicates (state, process, exposure or response), and a context of use. Blood lactate used to indicate tissue hypoperfusion in shock is one.
- Sign BCSO:0189: a manifestation identified at the bedside; a biomarker is defined by its indicating role and validation, often by laboratory assay.
- Measurement record BCSO:0097: the stored value; a biomarker is the characteristic in its indicating role.
- Diagnostic result BCSO:0120: one result of a test; the biomarker is the measured characteristic across results.
- Surrogate endpoint: a biomarker validated to substitute for a clinical outcome; most biomarkers are not surrogates [S1, high].

## 4. Necessary conditions
- A measured characteristic with a defined procedure.
- A declared target of indication (state, process, exposure or response).
- A context of use that bounds the indication.

## 5. Required attributes
- `analyte` or `characteristic` (code), `specimen`, `method`, `value`, `unit`, `time`, `reference_interval_ref`, `context_of_use`, `category` (diagnostic, monitoring, prognostic, predictive, response, safety, susceptibility), `measurement_uncertainty`.

## 6. Connections
- is_a Indicator (release parent, BCSO:0099).
- has unit (BCSOR:079) BCSO:0242 Unit of measure: mmol/L for lactate and base deficit.
- has reference interval (BCSOR:082) BCSO:0247 Reference interval: resting lactate under about 2 mmol/L.
- has measurement uncertainty (BCSOR:081) BCSO:0245 Measurement uncertainty: point-of-care versus central laboratory differences.
- evidence for (BCSOR:029) BCSO:0113 Hypothesis: "oxygen delivery is below demand".
- has trend (BCSOR:072) BCSO:0223 Trend: lactate clearance after resuscitation.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: lactate also rises with seizures, metformin, liver failure and adrenaline infusion.
- Incoming: Allostatic load BCSO:0070 and Adaptive burden BCSO:0069 manifest as it.

## 7. Domain profile bindings
LOINC codes analytes with specimen and method (for example lactate in venous or arterial blood); UCUM codes units; HL7 FHIR R4 Observation carries them [S2, high]. The BEST glossary supplies the biomarker categories [S1, high].

## 8. Physiological exemplar
In haemorrhagic shock, falling oxygen delivery drives anaerobic glycolysis and lactate rises; base deficit rises with metabolic acidosis [S3, high]. Base deficit classes for hypovolaemic shock have been proposed at 2 or less, over 2 to 6, over 6 to 10, and over 10 mmol/L, tracking transfusion need [S4, moderate]. Lactate above 2 mmol/L is part of the Sepsis-3 septic shock definition, a different context of use [S5, high].

## 9. Failure and pathophysiology
Biomarkers fail through confounding (lactate raised by adrenaline or liver failure, A15), pre-analytic error (tourniquet, delay), assay differences, and context drift: a cut-off validated in sepsis transferred to trauma without validation. A normal lactate does not exclude occult hypoperfusion. [authoring judgment] [S1, high]

## 10. Observables and measurement
Analyte concentration with unit, specimen type, method and time. Blood gas lactate and base deficit (mmol/L), haemoglobin (g/L), fibrinogen (g/L), viscoelastic test parameters [S3, high] [S6, high].

## 11. Temporal behaviour
Lactate rises within minutes of hypoperfusion and falls over hours with restored delivery and hepatic clearance; serial values (clearance) carry more information than one value [S6, moderate]. Haemoglobin lags acute blood loss until haemodilution [S3, high].

## 12. Clinical reasoning use
Question: does this measured value indicate the state or process we think, in this context? Ignoring the class's context-of-use bound leads to reading a single lactate as proof of shock or a normal early haemoglobin as proof of no bleeding. [authoring judgment]

## 13. Intervention and pharmacological evidence
Guidelines recommend serum lactate and/or base deficit to estimate and monitor bleeding and shock in trauma [Evidence: guideline] [S6, high]. Early haemoglobin alone is not recommended as an isolated marker of bleeding [Evidence: guideline] [S6, high].

## 14. Non-biological realization
Oil-analysis wear-metal concentration used as an indicator of engine wear, valid only for a declared engine type and sampling regime. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
B = ⟨characteristic x, value y ± u, unit, t, CoU⟩; indicator mapping f_CoU: y → P(state | y), valid only for (population, setting) ∈ CoU; trend β = Δy/Δt with clearance = (y_0 − y_t)/y_0.

## 16. Parameters and ranges
- lactate threshold in Sepsis-3 septic shock definition | Lac_sepsis | above 2 | mmol/L | [S5, high]
- base deficit class I upper bound | BD_I | 2 or less | mmol/L | [S4, moderate]
- base deficit class IV lower bound | BD_IV | above 10 | mmol/L | [S4, moderate]

## 17. Computational realization
A typed measurement in RT06 (event-sourced state store) with unit and procedure checked by RT04 (type and unit checker); RT05 (semantic validator) refuses to apply a threshold outside the biomarker's declared context of use and keeps the value as evidence, not state; RT11 (monitor) tracks trends such as lactate clearance. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Biomarker; biomarkers are evidence for terms such as BurdenAboveCeiling in P003 but the class is not a predicate argument.

## 19. Executable check
`biomarker_use_valid(b, use)` refuses a value with no unit or specimen, refuses comparison with a threshold whose context of use excludes the current population or setting, and refuses a causal reading from co-variation alone (A15).

## 20. Falsifier
If base deficit or lactate class at admission did not stratify transfusion need or mortality in an independent trauma cohort, the indicating role attached to them here would be unsupported.

## 21. Competency questions
- What does this lactate indicate in this patient, given adrenaline infusion and liver function?
- Is lactate clearing with resuscitation?

## 22. Axiom bindings
- A03 Observation-state separation: the biomarker value is evidence about perfusion, not perfusion.
- A15 Association non-equivalence: co-variation of a biomarker with outcome does not make it causal.
- A42 Measurement determinacy: value, unit, procedure, time and context must be declared.
- A45 Reference contextuality: reference intervals and cut-offs name their population and setting.

## 23. Source register
- S1: FDA-NIH Biomarker Working Group, 2016, BEST (Biomarkers, EndpointS, and other Tools) Resource, glossary and biomarker categories.
- S2: Regenstrief Institute, LOINC; Unified Code for Units of Measure (UCUM); HL7 International, FHIR Release 4 (4.0.1), 2019, Observation resource.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, Philadelphia, ISBN 978-0-323-59712-8; chapter 24, Circulatory Shock and Its Treatment, and chapter 31, Acid-Base Regulation (page not verified); verified 2026-12-18.
- S4: Mutschler M et al., 2013, Renaissance of base deficit for the initial assessment of trauma patients: a base deficit-based classification for hypovolemic shock developed on data from 16,305 patients derived from the TraumaRegister DGU, Critical Care 17(2):R42.
- S5: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.
- S6: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.

## 24. Known gaps and limitations
The release definition names measured characteristics but not context of use, which the BEST framework treats as essential; this record adds it as a necessary condition, a gap in the text inherited from RC-2.2. Lactate thresholds for trauma are less standardized than for sepsis. The parent Indicator BCSO:0099 also covers composite scores, so the biomarker/indicator boundary rests on "measured characteristic".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
