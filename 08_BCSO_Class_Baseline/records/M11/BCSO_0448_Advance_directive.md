---
id: BCSO:0448
label: Advance directive
module: M11
parent: BCSO:0179
constraints: A12, A25, A26, A35
predicates: none
links:
  - BCSOR:105 BCSO:0445 | triggered by: the directive takes effect when the person is found to lack decision-making capacity for the decision at hand
  - BCSOR:091 BCSO:0271 | the directive records the person's preferences about future treatment
  - BCSOR:053 BCSO:0447 | authorized by: the principal issued it while capable; its authority derives from them
  - BCSOR:115 BCSO:0133 | gates: a valid, applicable refusal blocks the refused intervention
  - BCSOR:103 BCSO:0459 | is about: the ceiling of treatment it sets (for example no CPR, no mechanical ventilation)
  - BCSOR:060 BCSO:0196 | recorded in: the directive and its validity checks are held in clinical documentation
---
# BCSO:0448 Advance directive

## 1. Identity
ID BCSO:0448, label Advance directive, module M11 Governance & Workflow, RC-3.0 parent BCSO:0179 Policy. Tier 2.
Definition (RC-3.0 additions): "A policy issued by an agent while it has decision-making capacity, stating preferences or delegating authority for decisions that take effect if capacity is later lost."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A normative information content entity issued by a principal about future actions on themselves. Parent Policy (BCSO:0179) fits: it governs permissible action. It also carries a delegation of authority when it names a proxy. [authoring judgment]

## 3. Scope and distinctions
Instances: a written advance decision to refuse treatment, including blood transfusion; a living will; a lasting power of attorney for health and welfare decisions [S2, high]; a POLST-type physician order derived from a directive.
- Consent BCSO:0444: contemporaneous authorization by a capable principal; the directive is prospective and applies only when capacity is lost.
- Decision-making capacity BCSO:0445: the trigger; capacity is decision-specific.
- Intervention ceiling BCSO:0459: the ceiling may be set by a directive, by goals of care, or by clinical judgment.
- Order BCSO:0194: a clinician's instruction; a DNACPR order may implement a directive but is not one.

## 4. Necessary conditions
- Issued by the principal while capable.
- States preferences or delegates authority for future decisions.
- Takes effect only on loss of capacity. If the person is capable, contemporaneous consent or refusal governs.

## 5. Required attributes
- `principal_ref`, `issued_at`, `capacity_at_issue_evidence`, `content` (refusals, preferences, proxy), `scope` (interventions, circumstances), `form` (written, signed, witnessed), `version` and `revoked`/`superseded_by` (A35), `jurisdiction`, `document_ref`.

## 6. Connections
- is_a BCSO:0179 Policy (RC-3.0 parent).
- triggered by (BCSOR:105) BCSO:0445 Decision-making capacity: loss of capacity activates it.
- has preference (BCSOR:091) BCSO:0271 Preference: the person's wishes.
- authorized by (BCSOR:053) BCSO:0447 Principal: the issuer.
- gates (BCSOR:115) BCSO:0133 Intervention: an applicable refusal blocks the intervention.
- is about (BCSOR:103) BCSO:0459 Intervention ceiling.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.

## 7. Domain profile bindings
England and Wales legal profile: Mental Capacity Act 2005, sections 24 to 26 (advance decisions to refuse treatment) and section 9 (lasting powers of attorney) [S2, high]. US profile: Patient Self-Determination Act 1990 requires participating facilities to inform patients of their right to make advance directives [S3, high].

## 8. Physiological exemplar
A Jehovah's Witness patient with massive haemorrhage after trauma arrives unconscious carrying a signed advance decision refusing blood transfusion. Under the Mental Capacity Act, a valid and applicable advance decision refusing life-sustaining treatment must be in writing, signed and witnessed and state that it applies even if life is at risk; if so, it binds the team, which proceeds with non-blood strategies (haemostasis, tranexamic acid, cell-free volume) [S2, high]. [authoring judgment]

## 9. Failure and pathophysiology
Failures: the directive is not found in time; validity or applicability is uncertain (vague wording, circumstances not anticipated); it was revoked or superseded orally; or it is applied while the person still has capacity. Reasoning error: collapsing "unknown whether a directive exists or applies" into "no directive" (A12). [authoring judgment]

## 10. Observables and measurement
Existence, form, date, witnesses and scope are documentary facts checked against the jurisdiction's requirements; applicability is a judgment recorded with reasons [S2, high].

## 11. Temporal behaviour
Dormant from issue until capacity is lost; may be revoked or superseded at any time while capable; later versions supersede earlier ones. [authoring judgment]

## 12. Clinical reasoning use
Question: what would this person want, or whom did they appoint, now that they cannot decide? Among older adults who needed decisions before death, those with advance directives commonly received care consistent with their stated preferences [S4, moderate]. Ignoring the class lets default escalation override a refusal the person made. [authoring judgment]

## 13. Intervention and pharmacological evidence
A valid and applicable advance decision refusing treatment has the same effect as a contemporaneous refusal in England and Wales [Evidence: guideline] [S2, high]. Advance directives are associated with care consistent with preferences, from observational data [Evidence: observational] [S4, moderate].

## 14. Non-biological realization
Pre-committed principal instructions for an agent that apply when the principal is unreachable: shutdown conditions, escalation contacts, data-retention wishes, with versioning and revocation. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
d = (principal p, issued t_0, content C, scope S, form F, version v, revoked r). Active(d, decision k, t) ⇔ ¬Capable(p, k, t) ∧ Valid(F, jurisdiction) ∧ ¬r ∧ Applicable(S, k) ∧ v is the latest version. If Active and C refuses intervention a, then ActionAdmissible(a) = FALSE.

## 16. Parameters and ranges
Not warranted: an advance directive has validity conditions and content, not numeric parameters with population ranges.

## 17. Computational realization
An `AdvanceDirective` record linked to the principal, versioned in RT06 (event-sourced state store). When RT11 (monitor) records loss of capacity, RT09 (assurance kernel) evaluates applicability and blocks refused interventions; RT03 (ontology and profile resolver) supplies jurisdiction validity rules; RT12 replays which version was applied and why. [authoring judgment]

## 18. Predicate roles
No predicate names this class. An active refusal makes P007 ActionAdmissible FALSE for the refused intervention; when existence or applicability is UNKNOWN, P016 SafeAbstentionRequired routes the decision to the authorized clinician under the profile's emergency exception. [authoring judgment]

## 19. Executable check
`directive_applies(directive, decision, capacity_state)` refuses activation while capacity is present, refuses a directive lacking the jurisdiction's required form for refusal of life-sustaining treatment, refuses a superseded version, and returns UNKNOWN (not FALSE) when applicability is uncertain.

## 20. Falsifier
If patients with documented directives received care no more consistent with their stated preferences than those without, the class would not be doing its job in practice.

## 21. Competency questions
- Does a valid, applicable advance directive or appointed proxy exist for this decision?
- Which version applies, and what does it refuse or permit?

## 22. Axiom bindings
- A12 Uncertainty explicitness: unknown existence or applicability is not "no directive".
- A25 Authority before mutation: the directive constrains who may authorize treatment.
- A26 Audit reconstructability: the directive used and the applicability judgment are reconstructable.
- A35 Version provenance: the applied version must be identifiable; later versions supersede.

## 23. Source register
- S1: Beauchamp TL and Childress JF, 2019, Principles of Biomedical Ethics, 8th edition, Oxford University Press; respect for autonomy, surrogate decision making (chapter/page to confirm).
- S2: UK Parliament, Mental Capacity Act 2005, sections 9 and 24 to 26, legislation.gov.uk.
- S3: United States Congress, Patient Self-Determination Act of 1990, part of the Omnibus Budget Reconciliation Act of 1990, Public Law 101-508.
- S4: Silveira MJ, Kim SYH and Langa KM, 2010, Advance directives and outcomes of surrogate decision making before death, New England Journal of Medicine 362(13):1211 to 1218.

## 24. Known gaps and limitations
The definition joins two kinds: instructional directives (preferences) and proxy directives (delegated authority). The second is closer to Authority (BCSO:0174); a profile may need to split them. Field 2 cites the autonomy basis to S1: respect for autonomy grounds prospective refusals [S1, high]. No relation reads "delegates authority to"; wished relation: "delegates to / delegate of".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
