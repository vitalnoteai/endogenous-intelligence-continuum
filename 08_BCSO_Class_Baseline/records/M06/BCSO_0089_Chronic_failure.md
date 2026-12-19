---
id: BCSO:0089
label: Chronic failure
module: M06
parent: Failure mode
constraints: A02, A07, A08
predicates: none
links:
  - BCSOR:070 BCSO:0222 | persists for: chronic failure is defined by persistence over a domain-defined interval
  - BCSOR:023 BCSO:0050 | depletes: chronic failure erodes reserve capacity
  - BCSOR:025 BCSO:0074 | contributes to: chronic failure lowers the threshold for decompensation under a new stressor
---
# BCSO:0089 Chronic failure

## 1. Identity
ID BCSO:0089, label Chronic failure, module M06 Dysfunction & Pathology, RC-3.0 parent Failure mode.
RC-3.0 definition: "A failure mode in which the failure state persists across a domain-defined interval, often with adaptation or compensation."
Development record. RC-3.0 definition controls.

## 2. Ontological category
An information content entity, by inheritance from Failure mode BCSO:0079: the manner of failing distinguished by a failure state that persists across a domain-defined interval. RC-3.0 states this in the definition, so the class is the mode and the persisting failure state in a particular patient or item is an occurrence that the mode describes. [authoring judgment]

## 3. Scope and distinctions
An instance names the failure, the domain-defined interval and evidence of persistence across it. Chronic heart failure with reduced ejection fraction; chronic kidney disease (abnormality of kidney structure or function present for more than 3 months).
- Acute failure BCSO:0088: rapid onset. Chronic is about persistence; acute-on-chronic failure is both.
- Residual dysfunction BCSO:0094: the dysfunction state persisting after the primary process stabilizes. That state is described by this mode once it outlasts the domain-defined interval; the state stays BCSO:0094 and the mode stays here.
- Compensation BCSO:0065 and Adaptation BCSO:0064: chronic failure often carries both; neither makes it resolved (A07).
- Pathological state BCSO:0080: broader; chronic failure is a persistent failure of a requirement or function.

## 4. Necessary conditions
- A failure of a requirement or function.
- A domain-defined interval.
- Evidence the failure persists across that interval.

## 5. Required attributes
- `failure_ref`, `interval_definition`, `first_documented`, `persistence_evidence[]`, `compensation_refs[]`, `adaptation_refs[]`, `stage` or severity.

## 6. Connections
- is_a Failure mode (release parent, BCSO:0079 in this module).
- persists for (BCSOR:070) BCSO:0222 Duration: for chronic kidney disease, more than 3 months.
- depletes (BCSOR:023) BCSO:0050 Reserve capacity: chronic heart failure leaves less cardiac reserve to compensate for blood loss.
- contributes to (BCSOR:025) BCSO:0074 Decompensation: acute-on-chronic decompensation under a new stressor such as haemorrhage or infection.
- Incoming: Acute failure BCSO:0088 precedes it.

## 7. Domain profile bindings
In a renal profile, chronic kidney disease aligns with the KDIGO 2012 definition [S1, high]; in a cardiology profile, chronic heart failure aligns with the ESC 2021 definition [S2, high]. No general code exists for the class.

## 8. Physiological exemplar
Chronic heart failure: reduced cardiac output is partly compensated by sympathetic activation, the renin-angiotensin-aldosterone system and ventricular remodelling, which preserve output at the cost of further damage [S2, high] [S3, high]. Such a patient has less reserve to compensate for haemorrhage and may decompensate at smaller blood losses [S4, high].

## 9. Failure and pathophysiology
Chronic compensation can become maladaptive (neurohumoral activation driving remodelling) [S3, high]. Reasoning failures: reading a stable compensated chronic failure as health (A07, A08); attributing a new acute deterioration to the chronic failure and missing a new cause [authoring judgment].

## 10. Observables and measurement
Repeated measures across the interval: estimated glomerular filtration rate (mL/min/1.73 m²) and albuminuria for kidney disease; ejection fraction (percent), natriuretic peptides (pg/mL) and functional class for heart failure [S1, high] [S2, high].

## 11. Temporal behaviour
Persists for months to years; may be stable, slowly progressive or punctuated by acute decompensations [S2, high].

## 12. Clinical reasoning use
Question: is this a long-standing failure with established compensation, and how much reserve is left for a new stressor? Ignoring the class misjudges the response to haemorrhage or fluid in a patient with chronic heart or kidney failure [S4, high].

## 13. Intervention and pharmacological evidence
In chronic heart failure with reduced ejection fraction, guideline-directed therapy (ACE inhibitor or ARNI, beta blocker, mineralocorticoid receptor antagonist, SGLT2 inhibitor) reduces mortality and hospitalization; it blocks maladaptive compensation [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A data centre running for months with one cooling unit failed, with remaining units at raised duty and no margin for a heat wave. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Chronic(f) ≡ ∀ t ∈ [t_0, t_0 + T_dom]: Fail(f, t), where T_dom is the domain interval; with compensation u(t) > u_0 sustained across the interval when present.

## 16. Parameters and ranges
- KDIGO CKD persistence interval | T_CKD | more than 3 | months | [S1, high]

## 17. Computational realization
A persistence qualifier on a failure assertion, computed by RT11 from repeated measurements across the domain interval. RT05 refuses "chronic" with a single measurement; P002 evaluation keeps the deficit open when the chronic failure is compensated (A07). [authoring judgment]

## 18. Predicate roles
No release predicate names Chronic failure. A compensated chronic failure satisfies P002 Compensated, and lowered reserve feeds P005 ReserveAdequate [S5, high]. [authoring judgment]

## 19. Executable check
A validator refuses a chronic label with fewer than two measurements spanning the domain interval, refuses a "stable, therefore healthy" inference while compensation is active, and refuses a chronic label when the domain interval is undeclared.

## 20. Falsifier
If the failure labelled chronic resolves fully within the domain interval without treatment, or measurements across the interval do not show persistence, the label is wrong.

## 21. Competency questions
- How long has this failure persisted, against which domain interval?
- What compensation and adaptation are holding it, at what cost?
- How much reserve does it leave for a new stressor?

## 22. Axiom bindings
- A02 State-time binding: persistence requires an interval with time-indexed evidence.
- A07 Compensation distinction: chronic compensated failure is not recovery.
- A08 Health beyond output: stable output under chronic compensation is not health.

## 23. Source register
- S1: KDIGO CKD Work Group, 2013, KDIGO 2012 clinical practice guideline for the evaluation and management of chronic kidney disease, Kidney International Supplements 3(1).
- S2: McDonagh TA et al., 2021, 2021 ESC Guidelines for the diagnosis and treatment of acute and chronic heart failure, European Heart Journal 42(36).
- S3: Hall JE and Hall ME, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, published June 2020, ISBN 978-0-323-59712-8, chapter 22, Cardiac Failure (page not verified); verified 2026-12-18.
- S4: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; shock chapter and geriatric trauma chapter (chapter/page not verified); verified 2026-12-18.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P002 and P005.

## 24. Known gaps and limitations
RC-3.0 C032 reworded this definition as "a failure mode in which" the failure state persists, so the class is now a description and the persisting state it describes is kept separate; the same rewording was applied to the sibling modes under Failure mode BCSO:0079. "Often with adaptation or compensation" is still descriptive, not a condition, so it is not treated as necessary.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
