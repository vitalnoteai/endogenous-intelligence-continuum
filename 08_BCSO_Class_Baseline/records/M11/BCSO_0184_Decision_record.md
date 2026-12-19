---
id: BCSO:0184
label: Decision record
module: M11
parent: Information content entity
constraints: A12, A26, A35, A51
predicates: none
links:
  - BCSOR:040 BCSO:0101 | the recorded decision is justified by a named evidence set
  - BCSOR:032 BCSO:0104 | the record states the uncertainty under which the decision was made
  - BCSOR:053 BCSO:0174 | the record names the authority under which the decision was taken
  - BCSOR:031 BCSO:0109 | the record carries provenance: author, time, source systems, versions
  - BCSOR:039 BCSO:0024 | the decision targets an outcome specification that its monitoring obligation checks
  - BCSOR:093 BCSO:0273 | where a decision rule was applied, the record names the rule and its version
---
# BCSO:0184 Decision record

## 1. Identity
ID BCSO:0184, label Decision record, module M11 Governance & Workflow, RC-3.0 parent Information content entity.
RC-3.0 definition: "Record containing the decision, alternatives, evidence, uncertainty, rationale, authority, and outcome-monitoring obligation."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity documenting one decision. Parent Information content entity fits. It is about a decision process, not the process itself. [authoring judgment]

## 3. Scope and distinctions
An instance records one decision with its seven required elements. Examples: "Activate massive transfusion protocol at 02:21; alternatives: continue crystalloid, give two units and reassess; evidence: SBP 82 mmHg, HR 128/min, positive FAST, penetrating mechanism (ABC 4/4); uncertainty: source of bleeding not localized; rationale: predicted massive transfusion; authority: trauma team leader; monitoring: lactate and haemodynamics every 15 minutes, review at 6 units". An architecture decision record for a decision-support release is a computational example.
- Audit trail BCSO:0182: the ordered log of everything; a decision record is one structured entry in it.
- Clinical documentation BCSO:0196 (M12): narrative notes, which may contain decisions without alternatives or monitoring obligations.
- Authorization BCSO:0201 (M12): a subclass recording a grant or denial for a healthcare service under payer policy.
- Intervention rationale BCSO:0140 (M09): one of the elements of a decision record, not the record.
- Override BCSO:0176: an act whose record is usually a decision record with the default listed as an alternative.

## 4. Necessary conditions
- The decision itself (choice and time).
- At least one considered alternative, including "do nothing" or "defer" where relevant. Without alternatives the record cannot show that a choice was made.
- Evidence, uncertainty, rationale and authority, each present or explicitly marked UNKNOWN (A12).
- An outcome-monitoring obligation: what will be checked, when, and who owns it. Without it the decision cannot be evaluated against its intent.

## 5. Required attributes
- `decision`, `decided_at` (A02), `alternatives[]` with reasons for rejection, `evidence_set_ref`, `uncertainty`, `rationale`, `authority_ref`, `decider_ref`, `objective_refs[]`, `decision_rule_ref` with version (if any), `monitoring_obligation` with criteria, deadline and owner, `versions` (policy, model, profile).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- justified by (BCSOR:040) BCSO:0101 Evidence set: the vital signs, FAST result and mechanism at decision time.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: bleeding source unknown; pelvic contribution not excluded.
- authorized by (BCSOR:053) BCSO:0174 Authority: the team leader's protocol-activation authority.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: who wrote it, from which systems, with which versions.
- targets (BCSOR:039) BCSO:0024 Outcome specification: haemodynamic stabilization and falling lactate within a declared horizon.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: the ABC score threshold of 2 or more.
- Incoming: Audit trail BCSO:0182 has it as part; Human review BCSO:0175 and Override BCSO:0176 are recorded in it; Authorization BCSO:0201 is a subclass.

## 7. Domain profile bindings
Not warranted: no clinical terminology code matches a structured decision record with alternatives and monitoring obligation; architecture decision records are a convention, not a code system.

## 8. Physiological exemplar
Not warranted: a decision record is an information artifact; the physiological values it cites belong to the evidence and state classes it references, as in the example in field 3.

## 9. Failure and pathophysiology
Common failures: alternatives not recorded, so later review cannot tell whether the option that would have worked was considered; uncertainty omitted, so a reasonable decision under uncertainty looks like an error in hindsight; no monitoring obligation, so no one checks whether the decision achieved its intent; and no authority, so accountability is unclear. Structured evidence-to-decision frameworks address the first two by requiring explicit options, criteria and judgments [S1, moderate].

## 10. Observables and measurement
Completeness against the seven required elements (proportion present), proportion of monitoring obligations met by their deadline, and proportion of records whose evidence references resolve are measurable [authoring judgment].

## 11. Temporal behaviour
Written at the time of the decision and immutable thereafter; later reassessment creates a new linked record. Its monitoring obligation has a deadline, after which P008 requires escalation if it is unmet. [authoring judgment]

## 12. Clinical reasoning use
Question: why was this done, what else was considered, and how will we know if it worked? For massive transfusion activation, recording the ABC criteria, the alternatives and the monitoring plan allows later review of over- and under-activation [S2, moderate]. Ignoring the class means decisions are judged on outcome alone, which confuses bad luck with bad reasoning. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a decision record is documentation rather than an intervention; evidence for the decision it records belongs to that decision's intervention class.

## 14. Non-biological realization
An architecture decision record in software engineering, giving context, decision, status, alternatives and consequences [S3, moderate]. Mapping kind: structural; the frozen class adds authority, uncertainty and a monitoring obligation that ADR templates usually lack.

## 15. Mathematical representation
A tuple Δ = (d, t, A, E, U, ρ, α, M) with chosen option d ∈ A, the alternative set A, evidence set E, uncertainty U, rationale ρ, authority α, and monitoring obligation M = (criteria, horizon, owner). A51 requires that the record also name the objective and constraints, so ρ includes references to them.

## 16. Parameters and ranges
- ABC score threshold used to justify activation in the exemplar | ABC | 2 or more of 4 criteria | score points | [S2, moderate]

## 17. Computational realization
A `DecisionRecord` entity written by RT10 at the moment an action is executed or deliberately withheld, appended to the RT06 log. RT11 opens the monitoring obligation and tracks it to closure; RT12 replays the decision from its evidence references and versions. RT05 refuses records missing any required element unless the element is explicitly UNKNOWN. [authoring judgment]

## 18. Predicate roles
No release predicate names Decision record in its source basis. Its monitoring obligation is input to P008 ObligationsResolved; its evidence references are the E argument of P006 EvidenceSufficient; its version references are read by P014 VersionClosed [S4, high].

## 19. Executable check
`record_decision(record)` refuses a record with no alternatives, refuses a record with no authority or no monitoring obligation, refuses evidence references that do not resolve, refuses a missing uncertainty field (it must be filled or explicitly UNKNOWN), and refuses edits after creation except as a linked amendment.

## 20. Falsifier
If retrospective reviewers reached the same conclusions about decision quality from records lacking alternatives, uncertainty and monitoring obligations as from complete records, these elements would not be doing the work the definition assigns them.

## 21. Competency questions
- What alternatives were considered, and why were they rejected?
- Under what authority and uncertainty was the decision taken?
- Has the outcome-monitoring obligation been met?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unknown elements are recorded as UNKNOWN, not omitted.
- A26 Audit reconstructability: the decision, actor, time and basis are reconstructable.
- A35 Version provenance: policy, model and rule versions used are recorded.
- A51 Decision objective explicitness: the record names objective, benefits and harms, constraints and authority.

## 23. Source register
- S1: Alonso-Coello P et al., 2016, GRADE Evidence to Decision (EtD) frameworks: a systematic and transparent approach to making well informed healthcare choices. 1: Introduction, BMJ 353:i2016.
- S2: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)?, Journal of Trauma 66(2):346 to 352.
- S3: Tyree J and Akerman A, 2005, Architecture decisions: demystifying architecture, IEEE Software 22(2):19 to 27.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P006, P008, P014.

## 24. Known gaps and limitations
RC-3.0 C087 corrected the broken hyphenation ("outcome- monitoring") in the definition, with no other wording change. It lists seven elements but not the objective, which A51 requires of a normative recommendation; this record adds objective references through the rationale. There is no BCSOR relation "has alternative"; alternatives are held as an attribute. The ABC score is a prediction tool with moderate accuracy in its derivation and validation cohorts, so its use in the exemplar does not imply it is sufficient alone.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
