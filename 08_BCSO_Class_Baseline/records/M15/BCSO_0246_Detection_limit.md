---
id: BCSO:0246
label: Detection limit
module: M15
parent: Information content entity
constraints: A12, A31, A44
predicates: none
links:
  - BCSOR:066 BCSO:0213 | has boundary condition: a detection limit holds only for its procedure, matrix and conditions
  - BCSOR:032 BCSO:0245 | the limit is derived from, and itself carries, measurement uncertainty near the boundary
---
# BCSO:0246 Detection limit

## 1. Identity
ID BCSO:0246, label Detection limit, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A procedure-specific boundary below or above which a target property cannot be reliably detected or quantified."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a declared boundary value attached to a procedure. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the limit of blank, limit of detection or limit of quantitation of an assay, or the upper limit of an analyser's reportable range; for a sensor, the floor below which a signal cannot be distinguished from noise.
- Measurement uncertainty BCSO:0245: dispersion at any level; a detection limit is a boundary defined from dispersion near zero (or near the top of the range).
- Reference interval BCSO:0247: a region of expected values in a reference population; a detection limit is a property of the procedure, not of any population.
- Decision threshold BCSO:0130: a value at which action changes; a detection limit may be used as one, but they are different objects.
- Missingness BCSO:0105: a result below the limit is censored information (the value is low), not missing.

## 4. Necessary conditions
- A specific procedure, matrix and set of conditions. A detection limit without a procedure is not an instance.
- A declared criterion: for example false-positive and false-negative rates, or a precision goal for quantitation.

## 5. Required attributes
- `procedure_ref`, `matrix`, `limit_type` (LoB, LoD, LoQ, upper reportable limit), `value`, `unit`, `criterion` (alpha, beta, CV goal), `determination_method`, `date`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: a limit established in serum does not transfer to whole blood or to a different reagent lot without verification.
- has uncertainty (BCSOR:032) BCSO:0245 Measurement uncertainty: LoB and LoD are computed from the standard deviation of blank and low-level samples.
- Incoming: Measurement act BCSO:0237 and Measurement procedure BCSO:0244 are constrained by it (BCSOR:018).

## 7. Domain profile bindings
CLSI EP17 defines the clinical laboratory protocol for limit of blank, limit of detection and limit of quantitation [S1, high]. In FHIR, a censored result is carried by Quantity.comparator ("<" or ">") rather than by a bare number [S2, high].

## 8. Physiological exemplar
Physiology does not fit the core of this class, which is about assays; the closest example in the emergency workflow is chest pain rather than haemorrhage. With a high-sensitivity cardiac troponin T assay, a result below the limit of detection (5 ng/L for that assay) at presentation, with symptom onset more than 3 hours earlier, is used in guideline pathways to rule out myocardial infarction [S3, moderate]. The censored value "< 5 ng/L" drives the decision; storing it as 5, or as missing, changes the pathway. In the haemorrhage case the same logic applies to analyser results above the upper reportable limit, which must be stored as "> limit". [authoring judgment]

## 9. Failure and pathophysiology
Reasoning fails when censored results are coerced to the limit, to zero, or to missing (A12), biasing means and trends; and when a limit verified for one matrix or lot is assumed to hold for another [S4, high] [authoring judgment].

## 10. Observables and measurement
Determined by replicate measurement of blank and low-concentration samples: LoB from the blank distribution, LoD from LoB plus low-sample variability, LoQ as the lowest level meeting a precision and bias goal [S4, high] [S1, high].

## 11. Temporal behaviour
Fixed for a procedure version and lot; re-verified at reagent lot or instrument change [S1, high].

## 12. Clinical reasoning use
Question: does "not detected" mean absent, or below what this method can see? Ignoring it leads to reading "undetectable" as zero, or to applying a rule-out pathway designed for one assay to another with a different limit. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a detection limit is a property of a procedure; treatments act on the patient, not on the limit.

## 14. Non-biological realization
The minimum detectable concentration of a gas leak detector, or the noise floor of a network monitor below which packet loss is not reported [S4, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
Following CLSI EP17 under normal assumptions: LoB = mean_blank + 1.645·SD_blank; LoD = LoB + 1.645·SD_low-concentration sample; LoQ = the lowest concentration at which total error or CV meets a declared goal [S4, high]. A result v is reported as "< LoD" (left-censored) when v < LoD.

## 16. Parameters and ranges
- one-sided 95 percent normal quantile used for LoB and LoD | z_0.95 | 1.645 | dimensionless | [S4, high]
- high-sensitivity troponin T limit of detection used in rule-out pathways | LoD_hsTnT | 5 | ng/L | [S3, moderate]

## 17. Computational realization
A `DetectionLimit` attribute on each procedure version, resolved by RT03 (ontology and profile resolver). RT05 (semantic validator) converts out-of-range raw values into censored quantity values and refuses numeric arithmetic that treats censored values as exact; statistical summaries use censored-data methods. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a detection limit as an argument; it shapes the values that state variables and evidence carry.

## 19. Executable check
`apply_limits(v, procedure)` returns a censored value when v is below LoD or above the upper limit. It refuses a limit with no procedure or matrix, refuses to store a censored value as exact, and refuses to reuse a limit across procedure versions without verification.

## 20. Falsifier
If treating censored results as exact numbers at the limit produced no change in decisions or trend estimates for a profile's assays, the requirement to keep them censored would be unnecessary there.

## 21. Competency questions
- Is this "undetectable" result below the limit of detection or truly absent?
- Which limit applies for this assay, matrix and reagent lot?

## 22. Axiom bindings
- A12 Uncertainty explicitness: censored results are not collapsed into zero, normal or missing.
- A31 Boundary-condition obligation: a detection limit is a declared validity limit of a procedure.
- A44 Procedure dependence: limits are specific to procedure and matrix.

## 23. Source register
- S1: Clinical and Laboratory Standards Institute, 2012, EP17-A2 Evaluation of detection capability for clinical laboratory measurement procedures, 2nd edition.
- S2: HL7 International, FHIR Release 4 (v4.0.1, 2019), Quantity data type, comparator element. Verified 2026-12-18.
- S3: Collet JP et al., 2021, 2020 ESC Guidelines for the management of acute coronary syndromes in patients presenting without persistent ST-segment elevation, European Heart Journal 42(14):1289 to 1367, doi:10.1093/eurheartj/ehaa575, PMID 32860058; 0 h/1 h algorithm and assay-specific cut-off table, figure and table numbers not verified. Verified 2026-12-18.
- S4: Armbruster DA and Pry T, 2008, Limit of blank, limit of detection and limit of quantitation, Clinical Biochemist Reviews 29(Suppl 1):S49 to S52.

## 24. Known gaps and limitations
The running haemorrhage exemplar fits poorly; the clearest clinical use is a troponin rule-out, outside the case. The release definition merges detection and quantitation ("detected or quantified") into one boundary, whereas practice distinguishes LoB, LoD and LoQ; profiles should record the type. The troponin limit is assay-specific and should be confirmed for any assay used.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
