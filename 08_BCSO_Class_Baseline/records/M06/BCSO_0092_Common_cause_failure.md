---
id: BCSO:0092
label: Common-cause failure
module: M06
parent: Failure mode
constraints: A14, A55
predicates: none
links:
  - BCSOR:026 BCSO:0008 | mediated by: the failures share an upstream cause through a common dependency
  - BCSOR:027 BCSO:0282 | moderated by: degeneracy, meaning structurally different elements for one function, lowers exposure to common-cause failure
  - BCSOR:037 BCSO:0126 | has severity: a common-cause failure is graded by how many redundant channels it removes
---
# BCSO:0092 Common-cause failure

## 1. Identity
ID BCSO:0092, label Common-cause failure, module M06 Dysfunction & Pathology, RC-3.0 parent Failure mode.
RC-3.0 definition: "A failure mode in which multiple failures are produced by a shared upstream cause or dependency."
Development record. RC-3.0 definition controls.

## 2. Ontological category
An information content entity, by inheritance from Failure mode BCSO:0079: the manner of failing in which several failures are produced by one shared cause or dependency. RC-3.0 states this in the definition, so the class is the catalogued common-cause mode of a safety analysis, and the set of failure events that occurs in a given plant or patient is an occurrence that the mode describes. [authoring judgment]

## 3. Scope and distinctions
An instance names at least two failures, the shared upstream cause or dependency, and evidence that the failures are not independent. In engineering: both redundant pumps lost to one flooded room, or two identical controllers to one software defect. In physiology: when sympathetic outflow is withdrawn (phase II of haemorrhage) or blocked (high spinal injury, anaesthetic induction), the chronotropic, inotropic and vasoconstrictor channels of compensation fail together because they share that outflow.
- Cascade BCSO:0091: failures in series, each causing the next. Common-cause failures arise in parallel from one source.
- Redundancy BCSO:0281: duplicate elements; common-cause failure is the way redundancy is defeated.
- Dependency BCSO:0008: the structural link through which the common cause acts.
- Etiologic factor BCSO:0083: the cause of one process; here the defining feature is that one cause produces several failures.

## 4. Necessary conditions
- At least two failures.
- A named shared upstream cause or dependency.
- Failure co-occurrence higher than independence predicts, or a direct causal path from the shared cause to each failure (A14).

## 5. Required attributes
- `failures[]`, `shared_cause_ref`, `dependency_ref`, `coupling_type` (shared resource, shared environment, shared design, shared signal), `beta` or other dependence estimate with uncertainty, `time`.

## 6. Connections
- is_a Failure mode (release parent, BCSO:0079 in this module).
- mediated by (BCSOR:026) BCSO:0008 Dependency: the shared power supply, shared sympathetic outflow, or shared blood supply.
- moderated by (BCSOR:027) BCSO:0282 Degeneracy: channels that differ in structure (neural and hormonal compensation) are less exposed than identical copies.
- has severity (BCSOR:037) BCSO:0126 Severity: the number of redundant channels lost together.

## 7. Domain profile bindings
In an engineering safety profile the class aligns with "common cause failure" in IEC 61508-4 and with the common-cause failure event of NUREG/CR-5485 [S1, high] [S2, high]. No clinical code exists. [authoring judgment]

## 8. Physiological exemplar
Cardiovascular compensation for haemorrhage runs through several effectors (heart rate, contractility, arteriolar and venous constriction) that share sympathetic outflow [S3, high]. Near 30 percent blood loss, a vagally mediated sympathoinhibitory phase can withdraw this outflow, so heart rate and vasoconstriction fall together while pressure collapses [S4, moderate]. High spinal cord injury removes the same shared outflow and produces neurogenic shock with hypotension and bradycardia [S5, high].

## 9. Failure and pathophysiology
Common-cause failure defeats redundancy: duplicated channels that share a cause fail together, so system reliability is far below the independent-failure estimate [S2, high]. The reasoning failure in the haemorrhage case test was a version of this: compensation was tracked through heart rate alone, and the phase II withdrawal that switched off several channels at once was read as reduced effort, not failure [authoring judgment].

## 10. Observables and measurement
Co-occurrence of failures in time across channels; in engineering, counts of common-cause events from operating experience and parameter estimates such as beta factor or alpha factors [S2, high]. Clinically, simultaneous loss of several compensatory signs: falling heart rate with falling pulse pressure and warm, vasodilated skin in neurogenic shock [S5, high].

## 11. Temporal behaviour
The failures occur together or within a short window after the shared cause acts; a latent shared defect can stay hidden until a common demand exposes all copies at once. [authoring judgment]

## 12. Clinical reasoning use
Question: do these several failures share one upstream cause, so that fixing it fixes all of them, and so that redundancy gave less protection than assumed? Ignoring the class treats the failures separately and overestimates reserve [S2, high].

Channels that share one upstream dependency must not be counted as independent evidence that compensation is active (P002 CompensationActive); their simultaneous withdrawal is a common-cause failure of compensation, not compensation no longer being needed. [authoring judgment]

## 13. Intervention and pharmacological evidence
Engineering defences against common-cause failure are separation, diversity and protection against shared environmental stresses, credited in IEC 61508 through a reduced beta factor [Evidence: guideline] [S1, high]. In neurogenic shock, vasopressors with chronotropic action restore the lost shared outflow functionally [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
Two redundant servers in one rack lost when the rack's power distribution unit fails; or one bad software update applied to all replicas. Mapping kind: structural; TM1 for the dependency structure with the shared sympathetic outflow. [authoring judgment]

## 15. Mathematical representation
For two channels A and B, independence gives P(A ∧ B) = P(A)P(B); common-cause dependence means P(A ∧ B) > P(A)P(B). In the beta-factor model the failure rate of each channel splits into λ = λ_ind + λ_CCF with β = λ_CCF / λ, and the probability that all redundant channels fail together is dominated by β λ when β λ ≫ λ_ind².

## 16. Parameters and ranges
- beta factor for logic subsystems in IEC 61508-6 | β_logic | about 0.5 to 5 (not verified against Table D.4) | percent | [S1, low]
- beta factor for sensors and final elements in IEC 61508-6 | β_field | about 1 to 10 (not verified against Table D.4) | percent | [S1, low]
- blood loss at which phase II sympathoinhibition typically appears | L_phaseII | about 30 | percent of blood volume | [S4, moderate]

## 17. Computational realization
A `CommonCauseFailure` group: a set of failure assertions linked to one shared-cause node through declared dependencies. RT07 tests co-occurring failures against shared upstream nodes in the topology before treating them as independent. RT05 and RT11 evaluate compensation across at least two effector channels and flag simultaneous withdrawal of channels that share an upstream dependency as possible common-cause failure of compensation, not as relief (see Compensation BCSO:0065). [authoring judgment]

## 18. Predicate roles
Not warranted: the canonical predicate table (release/RC-3.0/UBSRL_predicates_v3.0.csv) no longer names BCSO:0092 in the P002 source basis, and no other predicate reads common-cause failure as an input term. The caution that channels sharing one upstream dependency are not independent evidence of compensation now lives in field 12.

## 19. Executable check
A validator refuses to treat two compensatory or redundant channels as independent when they share a declared upstream dependency, refuses a common-cause claim with no named shared cause, and refuses to read simultaneous withdrawal of shared-dependency channels as recovery when the regulated function is falling.

## 20. Falsifier
If failures labelled common-cause occur no more often together than independence predicts, and removing or protecting the declared shared cause does not reduce their joint occurrence, the common-cause claim is wrong.

## 21. Competency questions
- Do these failures share an upstream cause or dependency?
- Which redundant or compensatory channels share one dependency, and so give less protection than their number suggests?
- Is simultaneous loss of several compensatory signs a common-cause failure rather than reduced need?

## 22. Axiom bindings
- A14 Causal-claim burden: the shared cause is a causal claim and needs a model.
- A55 Network reserve semantics: reserve held in redundant channels must account for shared dependency, which common-cause failure exploits.

## 23. Source register
- S1: IEC 61508:2010, Functional safety of electrical/electronic/programmable electronic safety-related systems, edition 2.0, International Electrotechnical Commission, 2010: Part 4 for the definition of common cause failure and Part 6 Annex D for the beta-factor method, whose Table D.4 converts a defence score into β for logic subsystems and for sensors or final elements (clause numbers and the Table D.4 values not verified against the standard text); verified 2026-12-18.
- S2: Mosleh A, Rasmuson DM and Marshall FM, 1998, Guidelines on modeling common-cause failures in probabilistic risk assessment, NUREG/CR-5485, US Nuclear Regulatory Commission.
- S3: Hall JE and Hall ME, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, published June 2020, ISBN 978-0-323-59712-8, chapter 18, Nervous Regulation of the Circulation and Rapid Control of Arterial Pressure (page not verified); verified 2026-12-18.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S5: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; spine and spinal cord trauma chapter (chapter/page not verified); verified 2026-12-18.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002.

## 24. Known gaps and limitations
The RC-2.2 finding recorded here, that P002 Compensated carried source_basis "BCSO:0065; BCSO:0092" [S6, high] and that Common-cause failure is no natural basis for a compensation predicate, is resolved: RC-3.0 removed BCSO:0092 from the P002 source basis and the owner then chose BCSO:0066 Compensatory mechanism as the intended second input (change C001), so the guess this record would not confirm is now settled and P002 is no longer bound here. RC-2.2 itself is unchanged. One gap remains in the release rather than in this record: change C019, which adds Domain profile BCSO:0209 to the P002 source basis, rewrites it from "BCSO:0065; BCSO:0066" to "BCSO:0065; BCSO:0209", so the canonical table no longer carries the BCSO:0066 that C001 added. Left for the release owner. RC-3.0 C032 reworded this definition as "a failure mode in which" multiple failures are produced, so the parent no longer has to carry an occurring set of failures. No relation reads "defeats" (common-cause failure defeats redundancy); moderated by Degeneracy is used instead. The IEC 61508-6 beta ranges in field 16 (0.5 to 5 percent for logic subsystems, 1 to 10 percent for sensors and final elements) were checked on 2026-12-18 but could not be confirmed: no accessible copy of Table D.4 was found (the table, "Calculation of β or βD", is confirmed to exist in Annex D), so the rows are graded low and marked not verified until checked against a licensed copy of IEC 61508-6:2010.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
