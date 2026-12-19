---
id: BCSO:0250
label: Measurement validity
module: M15
parent: Quality
constraints: A31, A39, A44
predicates: P006
links:
  - BCSOR:066 BCSO:0213 | has boundary condition: validity holds only for a declared use, population and context
  - BCSOR:068 BCSO:0209 | valid in domain profile: validity is established for use within a named profile
  - BCSOR:025 BCSO:0103 | measurement validity contributes to whether evidence is sufficient for a use
---
# BCSO:0250 Measurement validity

## 1. Identity
ID BCSO:0250, label Measurement validity, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Quality.
RC-3.0 definition: "Degree to which a measurement procedure and result support the intended interpretation for a declared use and context."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a measurement procedure-and-result pair relative to a use; graded, not binary. Parent Quality fits, though it is a relational quality: it does not exist without a declared use. [authoring judgment]

## 3. Scope and distinctions
An instance is "arterial lactate is valid as a marker of global hypoperfusion in the first hours of haemorrhagic shock, with known confounders", or "heart rate is not valid as a stand-alone measure of compensatory control effort in haemorrhage beyond about 30 percent loss".
- Measurement uncertainty BCSO:0245: precision and dispersion; a precise value can be invalid for the interpretation (precise heart rate, wrong construct).
- Calibration state BCSO:0248: whether an instrument meets its reference; a calibrated instrument can still be invalid for a use.
- Evidence quality BCSO:0102: quality of evidence for a proposition in general; measurement validity is specific to a measurement and its interpretation.
- Bias BCSO:0108: a systematic error; one threat to validity among several.
- Mapping confidence BCSO:0208: confidence in a translation mapping; validity is about measurement, not translation.

## 4. Necessary conditions
- A declared intended interpretation and use. Validity "in general" is not an instance.
- A declared population and context.
- Evidence about the relation between the measurement and the construct (content, criterion, construct or agreement evidence).

## 5. Required attributes
- `procedure_ref`, `intended_interpretation`, `use`, `population_and_context`, `validity_evidence[]` (type, source, strength), `known_threats[]` (bias, confounding, ceiling, invalid ranges), `grade`.

## 6. Connections
- is_a Quality (release parent, upper level).
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: lactate as a perfusion marker is confounded by liver failure, adrenaline infusion and metformin; pulse oximetry by carbon monoxide and by skin pigmentation.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: shock index validated for transfusion prediction in adult trauma registries, not in children or pregnancy.
- contributes to (BCSOR:025) BCSO:0103 Evidence sufficiency: an invalid measurement cannot make evidence sufficient, whatever its precision.

## 7. Domain profile bindings
Not warranted: there is no external code system for validity judgments; the COSMIN taxonomy names measurement properties but is a framework, not a code set to bind.

## 8. Physiological exemplar
The haemorrhage case test found that heart rate is not a valid stand-alone control-effort signal: during phase II decompensation, at roughly 30 percent blood loss, heart rate falls as sympathetic drive is withdrawn while pressure collapses [S1, moderate]. A falling heart rate there means failure, not recovery. Shock index has supporting criterion evidence for predicting transfusion need in adult trauma, with higher categories associated with more transfusion [S2, moderate]. Pulse oximetry illustrates a population boundary: in one large comparison, occult hypoxaemia (arterial saturation below 88 percent with pulse oximetry 92 to 96 percent) occurred about three times as often in Black as in White patients [S3, moderate].

## 9. Failure and pathophysiology
Validity fails by construct substitution (a proxy taken for the construct), by range restriction (a measure valid at rest but not in shock), by population shift, and by unmodelled confounding [S4, high]. A39 applies: models fed by a measurement should allow for its being invalid out of distribution. [authoring judgment]

## 10. Observables and measurement
Evidence for validity comes from content analysis, criterion comparison against a reference standard, construct-related tests (expected relations with other measures), and agreement analysis between methods [S4, high] [S5, high].

## 11. Temporal behaviour
Validity can change with the patient's state, as with heart rate before and after the phase II switch, and with practice change that alters the meaning of a measure [S1, moderate] [authoring judgment].

## 12. Clinical reasoning use
Question: does this measurement mean what I am using it to mean, here, for this patient? Ignoring it leads to treating heart rate normalization as recovery in late haemorrhage, and to trusting pulse oximetry in patients for whom it is known to overestimate saturation. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: validity is a quality of measurement for a use; interventions do not act on it, though some drugs (beta blockers) are threats to the validity of heart rate as a signal.

## 14. Non-biological realization
CPU utilization used as a proxy for user-perceived performance, valid only for CPU-bound services; or a fraud score validated on one market applied to another [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Validity V(π, I, U, C) is an ordinal grade assigned to procedure π for interpretation I, use U and context C from evidence E. Criterion validity can be quantified, for example as sensitivity, specificity or correlation with a reference standard over C; construct validity as agreement with predicted relations. V is defined only with I, U and C fixed.

## 16. Parameters and ranges
- blood volume loss at which heart rate ceases to be a valid effort signal | L_phaseII | about 30 | percent of blood volume | [S1, moderate]
- ratio of occult hypoxaemia frequency, Black to White patients, in one cohort | r_occult | about 3 | ratio | [S3, moderate]

## 17. Computational realization
A `ValidityAssertion` linking procedure, interpretation, use and context, resolved by RT03 (ontology and profile resolver). RT05 (semantic validator) refuses to use a measurement for an interpretation lacking a validity assertion in the profile, and refuses heart rate alone as a CompensationActive or control-effort input. RT09 (assurance kernel) treats evidence from measurements with unknown validity as insufficient for consequence-bearing action. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient(E, Use, Profile): validity for the proposed use is a precondition of sufficiency; an invalid or unknown-validity measurement cannot meet the scope policy. Bound as an input; the release source basis names BCSO:0101 [S6, high].

## 19. Executable check
`valid_for(procedure, interpretation, use, context)` returns a grade or UNKNOWN. It refuses to return valid when no validity evidence matches the context, refuses heart rate alone as an effort measure in haemorrhage beyond the phase II boundary, and refuses to treat UNKNOWN validity as valid.

## 20. Falsifier
If heart rate tracked control effort monotonically through severe haemorrhage, with no fall at phase II, the exemplar and the refusal in field 19 would be wrong.

## 21. Competency questions
- Is this measurement valid for the interpretation being made, in this context?
- Can a falling heart rate here be read as reduced effort?
- Which populations fall outside this measure's validated range?

## 22. Axiom bindings
- A31 Boundary-condition obligation: validity is stated with its limits of use and context.
- A39 Model-error allowance: models consuming a measurement represent the possibility that it is invalid out of distribution.
- A44 Procedure dependence: validity attaches to a specific procedure.

## 23. Source register
- S1: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S2: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S3: Sjoding MW, Dickson RP, Iwashyna TJ, Gay SE and Valley TS, 2020, Racial bias in pulse oximetry measurement, New England Journal of Medicine 383(25):2477 to 2478.
- S4: Messick S, 1995, Validity of psychological assessment, American Psychologist 50(9):741 to 749.
- S5: Mokkink LB et al., 2010, The COSMIN study reached international consensus on taxonomy, terminology, and definitions of measurement properties for health-related patient-reported outcomes, Journal of Clinical Epidemiology 63(7):737 to 745.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006.

## 24. Known gaps and limitations
The release parent Quality hides that validity is relational (procedure, interpretation, use, context). P006 is bound as an input though its release source basis does not name this class. The relation set has no "valid for use" relation; BCSOR:068 covers profiles but not specific interpretations. The occult hypoxaemia ratio comes from one cohort and should not be generalized without further sources.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
