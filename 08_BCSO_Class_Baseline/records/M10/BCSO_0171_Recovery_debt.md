---
id: BCSO:0171
label: Recovery debt
module: M10
parent: Quality
constraints: A08, A23, A34
predicates: P010
links:
  - BCSOR:068 BCSO:0209 | valid in domain profile: recovery debt exists only where a profile defines measurable criteria for it
  - BCSOR:025 BCSO:0163 | contributes to: unpaid recovery debt raises the risk of recurrence
  - BCSOR:027 BCSO:0069 | moderated by: the size of the debt depends on how much adaptive burden accumulated during compensation
---
# BCSO:0171 Recovery debt

## 1. Identity
ID BCSO:0171, label Recovery debt, module M10 Response, Recovery & Prevention, RC-3.0 parent Quality.
RC-3.0 definition: "Residual restoration work or vulnerability that remains after apparent functional normalization, expressed only where a target-domain profile defines measurable criteria."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of the system after apparent normalization: restoration still owed, or vulnerability still present. Parent Quality fits. The definition makes existence conditional on a profile, which is unusual for a quality (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance requires apparent functional normalization, a profile-defined measurable criterion, and a remaining shortfall on that criterion: after resuscitation from haemorrhagic shock, MAP and heart rate are normal but lactate is 3.5 mmol/L and base deficit is −6 mmol/L, signalling oxygen debt not yet repaid.
- Residual deficit BCSO:0161: a visible persistent loss after recovery has run its course. Recovery debt is hidden behind normal headline function and is expected to be repaid. Test: is the headline function normal?
- Recovery reserve BCSO:0051: the capability to pay the debt; debt is what is owed.
- Adaptive burden BCSO:0069: the cost accumulated during compensation; recovery debt is the part still unpaid after normalization.
- Apparent recovery (P010): the state in which recovery debt or other unmet criteria exist behind normal headline function.

## 4. Necessary conditions
- Apparent normalization of a declared headline function.
- A profile that defines measurable criteria for the debt. Without it, the class does not apply.
- A shortfall on those criteria.

## 5. Required attributes
- `headline_function_ref`, `profile_ref`, `criteria[]` with unit, `magnitude` per criterion, `assessed_at` (A02), `expected_repayment_horizon`, `recovery_reserve_ref`.

## 6. Connections
- is_a Quality (release parent, upper level).
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile: required by the definition.
- contributes to (BCSOR:025) BCSO:0163 Recurrence risk.
- moderated by (BCSOR:027) BCSO:0069 Adaptive burden: longer or deeper compensation leaves more to repay.
- Incoming: Complication BCSO:0170 increases burden on it; Reinjury or repeat failure BCSO:0169 is moderated by it.

## 7. Domain profile bindings
Not warranted: recovery debt is defined only inside a profile's own criteria, and there is no external code for the neutral construct.

## 8. Physiological exemplar
Oxygen deficit accumulated during haemorrhagic hypotension predicted death in dogs, with a deficit of about 120 mL/kg as the LD50 [S1, low]; in a canine model, oxygen debt, lactate and base excess predicted mortality better than blood pressure and cardiac output (LD50 values 113.5 mL/kg, 12.9 mmol/L and −18.8 mmol/L) [S3, moderate]. A model built on animal data suggests that the debt repaid in the first 2 hours of resuscitation, rather than restoration of volume per se, influences organ damage [S2, low]. Clinically, lactate and base deficit are recommended to estimate and monitor the extent of bleeding and shock [S4, high].

## 9. Failure and pathophysiology
Unpaid debt leads to organ dysfunction after apparent recovery, to vulnerability to a second insult, and to repeat failure on early return to load [S2, low] [authoring judgment]. The reasoning failure is the one A08 guards against: discharging or stepping down on normal output while debt remains.

## 10. Observables and measurement
Profile-defined: lactate (mmol/L), base deficit (mmol/L), central venous oxygen saturation (percent), in other domains deconditioning measures or tissue-repair markers [S3, moderate] [S4, high].

## 11. Temporal behaviour
Present from apparent normalization until repaid; lactate-based debt usually clears over hours once perfusion is adequate, tissue and reserve debts over days to weeks [authoring judgment].

## 12. Clinical reasoning use
Question: the numbers look normal, but what is still owed? Ignoring it produces apparent recovery and early step-down [authoring judgment].

## 13. Intervention and pharmacological evidence
Not warranted: no intervention is evaluated against recovery debt as such; restoring perfusion and reserve acts on its components, recorded in those records.

## 14. Non-biological realization
Technical debt after an incident: the service is back, but the hot-fix bypassed tests, backups are a day stale and the failover replica is not rebuilt [authoring judgment]. Mapping kind: heuristic; TM0.

## 15. Mathematical representation
Debt(t) = Σ_i w_i·max(0, c_i* − c_i(t)) over profile criteria c_i with targets c_i*, defined only when the headline function y(t) ∈ Y_normal; for oxygen debt, D_O2(t) = ∫ (VO2_baseline − VO2(τ)) dτ minus repayment to t. [authoring judgment]

## 16. Parameters and ranges
- lactate flag of persistent hypoperfusion | Lac | above 2 | mmol/L | [S4, high]
- profile weights for combining criteria | w_i | profile-defined | dimensionless | [authoring judgment]

## 17. Computational realization
A `RecoveryDebt` quality computed by RT05 (semantic validator) only when the active profile defines its criteria; otherwise RT05 records it as not applicable, not as zero. When headline function is normal and debt is positive, RT05 sets P010 ApparentRecovery TRUE and RT11 (monitor) keeps the recovery obligation open [S5, high]. [authoring judgment]

## 18. Predicate roles
- P010 ApparentRecovery(Z_t, Profile): input. Positive recovery debt behind normal headline function is a reason Recovered is FALSE or UNKNOWN, which is P010's definition. P010 names BCSO:0157 and BCSO:0235, not this class [S6, high].
- P009 Recovered reads it through BurdenAcceptable and ReserveAdequate. [authoring judgment]

## 19. Executable check
`recovery_debt(profile, headline, criteria)` refuses to compute a value when the profile defines no criteria (returns not applicable), refuses a value when the headline function is not normal (that is ongoing deficit, not debt), and refuses to report zero debt when any criterion is unmeasured.

## 20. Falsifier
If patients with positive recovery debt by the profile's criteria at apparent normalization had the same later rate of organ dysfunction, recurrence or repeat failure as those with none, the construct is not capturing a real vulnerability.

## 21. Competency questions
- Is the headline function normal while restoration is still owed?
- How large is the debt, by which profile criteria?
- Is there enough recovery reserve to repay it within the horizon?

## 22. Axiom bindings
- A08 Health beyond output: normal output does not show that debt is repaid.
- A23 Recovery burden test: recovery is not inferred while burden remains unpaid.
- A34 Semantic determinacy: debt exists only with profile-defined units and criteria.

## 23. Source register
- S1: Crowell JW and Smith EE, 1964, Oxygen deficit and irreversible hemorrhagic shock, American Journal of Physiology 206(2):313 to 316, doi:10.1152/ajplegacy.1964.206.2.313 (canine experiments); verified 2026-12-18.
- S2: Barbee RW, Reynolds PS and Ward KR, 2010, Assessing shock resuscitation strategies by oxygen debt repayment, Shock 33(2):113 to 122, doi:10.1097/SHK.0b013e3181b8569d (review); verified 2026-12-18.
- S3: Dunham CM, Siegel JH, Weireter L et al., 1991, Oxygen debt and metabolic acidemia as quantitative predictors of mortality and the severity of the ischemic insult in hemorrhagic shock, Critical Care Medicine 19(2):231 to 243, doi:10.1097/00003246-199102000-00020 (canine model); verified 2026-12-18.
- S4: Spahn DR et al., 2019, The European guideline on management of major bleeding and coagulopathy following trauma: fifth edition, Critical Care 23:98.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P009 and P010.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): making a quality's existence conditional on a profile ("expressed only where a target-domain profile defines measurable criteria") mixes ontology with profile governance; the record treats "not applicable" as distinct from zero. P010 does not name this class though it is the clearest input to ApparentRecovery. There is no relation saying a recovery process repays recovery debt or that recovery reserve pays it.
Source check 2026-12-18: S3 (Dunham 1991) is a canine model, not a clinical study; the clinical claim now rests on S4 alone and the lactate-clearance timing is authoring judgment. S1 title corrected (no "in dogs" in the published title). S2 restated to its abstract and graded low.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
