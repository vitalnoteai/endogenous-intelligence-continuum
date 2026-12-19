---
id: BCSO:0298
label: Rollback
module: M19
parent: Corrective intervention
constraints: A25, A26, A33, A35, A36
predicates: P013, P014
links:
  - BCSOR:044 BCSO:0296 | follows: rollback usually follows containment of the harmful change
  - BCSOR:040 BCSO:0297 | justified by: the incident or invalidity finding is the rationale for reverting
  - BCSOR:041 BCSO:0182 | requires precondition: the prior validated version must be reconstructable from the audit trail
  - BCSOR:053 BCSO:0174 | authorized by: reverting an authoritative configuration requires declared authority
  - BCSOR:048 BCSO:0149 | has adverse effect: rollback can lose data entered since the change or reintroduce fixed defects
  - BCSOR:100 BCSO:0300 | supported by safety case: the version rolled back to must still be covered by a valid safety case
---
# BCSO:0298 Rollback

## 1. Identity
ID BCSO:0298, label Rollback, module M19 Safety, Security & Adversarial Systems, RC-3.0 parent Corrective intervention.
RC-3.0 definition: "A controlled reversal to a prior validated configuration, model, state, or version after harmful or invalid change."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A deliberate process acting on an artifact's version: configuration, model, software state or rule set. Parent Corrective intervention fits for artifacts: rollback reverses the harmful change. It does not reverse consequences already realized in patients or the world (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the artifact, the harmful or invalid change, the prior validated version, who authorized the reversal, and what is lost. Reverting a sepsis-alert rule set to its previous version after an update floods clinicians with false alerts, restoring an infusion pump drug library after a mis-entered concentration limit, and a database transaction rollback are instances.
- Corrective intervention BCSO:0135: the parent; most corrections move forward (a fix), rollback moves back to a known version.
- Containment BCSO:0296: limits spread without reverting; rollback usually follows it.
- Recovery process BCSO:0157: restores function of the focal system; rollback restores a version, which may or may not restore function.
- Clinical reversal (protamine for heparin, stopping a drug): acts on the patient's physiology, not on a versioned artifact. Biological states cannot be rolled back to a prior version; such reversals are corrective interventions, not instances of this class.
- Override BCSO:0176: departs from a recommendation for one decision; rollback replaces the artifact that makes recommendations.

## 4. Necessary conditions
- A versioned artifact with a prior version that was validated.
- A change judged harmful or invalid.
- A controlled reversal: authorized, recorded and verifiable. An uncontrolled revert (restoring an unvalidated backup) is not a rollback in this sense.

## 5. Required attributes
- `artifact_ref`, `from_version`, `to_version`, `validation_ref` of the target version, `trigger` (incident or invalidity finding), `authority_ref` (A25), `time`, `data_loss` or reconciliation plan, `dependencies` that must also revert, `verification` after reversal, `safety_case_ref`.

## 6. Connections
- is_a Corrective intervention (release parent, M09).
- follows (BCSOR:044) BCSO:0296 Containment: stop the harmful change spreading, then revert.
- justified by (BCSOR:040) BCSO:0297 Incident: the false-alert flood or wrong dose limit is the rationale.
- requires precondition (BCSOR:041) BCSO:0182 Audit trail: the prior version and its validation evidence must be resolvable (P014).
- authorized by (BCSOR:053) BCSO:0174 Authority: the clinical safety officer or change advisory board.
- has adverse effect (BCSOR:048) BCSO:0149 Adverse effect: orders or data written under the new version may be lost or misread; defects fixed in the new version return.
- supported by safety case (BCSOR:100) BCSO:0300 Safety case: the old version's safety case must still hold for the current context.

## 7. Domain profile bindings
Not warranted: rollback is a software and configuration management practice with no clean code in a named clinical or safety terminology.

## 8. Physiological exemplar
No physiological process reverts to a prior validated version, so the honest instance is clinical-computational. In an emergency department, a new version of a deterioration-alert rule raises the alert rate sharply after deployment; the clinical safety officer authorizes reverting to the previous validated rule set, the change is recorded, and orders triggered under the new version are reviewed [S1, moderate] [authoring judgment].

## 9. Failure and pathophysiology
Rollback fails when the prior version is not reconstructable (missing configuration, unpinned dependencies), when data or schema have changed so that the old version cannot read them, when downstream systems were not reverted with it, and when the context has changed so that the old version is no longer safe [S2, moderate]. Machine-learning systems carry hidden configuration and data dependencies that make clean rollback harder than for ordinary software [S3, moderate].

## 10. Observables and measurement
Time from detection to completed rollback, verification that the deployed version hash matches the target, post-rollback behaviour against the pre-change baseline (for example alert rate per 100 admissions), and data reconciled [S2, moderate].

## 11. Temporal behaviour
Can complete in minutes for automated deployments and take days for clinical systems needing revalidation and staff communication. Consequences realized before the rollback persist after it. [authoring judgment]

## 12. Clinical reasoning use
Question: has a change to a clinical system caused harm, and can we safely return to the last version we know was safe? The error from ignoring the class is to keep patching forward under pressure, or to revert without checking that the old version is still valid for current data and workflows. [authoring judgment]

## 13. Intervention and pharmacological evidence
UK health IT clinical risk standards require manufacturers and deploying organizations to manage clinical risk across changes, including hazards introduced by updates, with a maintained safety case [Evidence: guideline] [S1, moderate].

## 14. Non-biological realization
Database transaction rollback; blue-green deployment switching traffic back to the previous release [S2, moderate]. Mapping kind: identity/reuse within software engineering; TM0 for any physiological analogy.

## 15. Mathematical representation
Let V be the version history with validated subset V_val. Rollback from v_n to v_k requires v_k ∈ V_val, k < n, and maps deployed configuration c(v_n) to c(v_k). Post-condition: hash(deployed) = hash(v_k) and Valid(v_k, context(t)) = TRUE. World state x(t) is not reverted: x(t+) = F(x(t), c(v_k)), not x(t_k). [authoring judgment]

## 16. Parameters and ranges
Not warranted: rollback times and acceptable data loss depend on the artifact and service and have no transferable reference values.

## 17. Computational realization
A `Rollback` action on a versioned artifact. RT09 (assurance kernel) gates it on authority (A25) and on the target version being validated and covered by a current safety case. RT12 replays decisions under both versions to confirm the reversal (P013), RT03 (ontology and profile resolver) resolves the target version (P014), and RT06 (event-sourced state store) appends the rollback without erasing the record of the harmful version (A26). RT05 (semantic validator) refuses to treat rollback as reversing patient-level consequences. [authoring judgment]

## 18. Predicate roles
- P014 VersionClosed: a rollback is executable only when every version material to the target configuration is resolvable and reconstructable [S4, high].
- P013 ReplayValid: replay of the pinned prior version reproduces its validated outputs within tolerance, which confirms the target is what was validated [S4, high]. No release predicate names this class. [authoring judgment]

## 19. Executable check
`rollback_valid(r)` refuses a rollback whose target version is not validated, not resolvable, not covered by a current safety case, or not authorized; refuses one that would delete the record of the harmful version; and refuses to mark realized harms as reversed.

## 20. Falsifier
If, after rollback, the system's behaviour did not match the prior validated version's behaviour on replayed inputs, the reversal was not a rollback to that version.

## 21. Competency questions
- Is there a validated prior version, and can it be reconstructed exactly?
- Is it still safe in the current context, and what is lost by reverting?
- Who authorized the rollback?

## 22. Axiom bindings
- A25 Authority before mutation: reverting authoritative configuration is gated by authority.
- A26 Audit reconstructability: the harmful version, the reversal and the actors are recorded.
- A33 No hidden semantic mutation: automated rollback cannot silently change authoritative state where review is required.
- A35 Version provenance: the versions involved are identifiable afterwards.
- A36 Reversibility awareness: rollback reverses the artifact, not irreversible consequences.

## 23. Source register
- S1: NHS England (formerly NHS Digital), DCB0129 Clinical Risk Management: its Application in the Manufacture of Health IT Systems, and DCB0160 Clinical Risk Management: its Application in the Deployment and Use of Health IT Systems (version and clause to confirm).
- S2: Humble J and Farley D, 2010, Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation, Addison-Wesley (page to confirm).
- S3: Sculley D et al., 2015, Hidden technical debt in machine learning systems, Advances in Neural Information Processing Systems 28.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P013 and P014.

## 24. Known gaps and limitations
Finding for the RC-2.2 core, carried into RC-3.0: the definition includes "state" among the things rolled back; for artifacts this is coherent, but for physical or biological systems a prior state cannot be restored by reversal, so the record restricts instances to versioned artifacts. Finding: P013 and P014 name only BCSO:0182 Audit trail in their source basis, though rollback depends on both. The alert-rule example is illustrative, not a documented case.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
