---
id: BCSO:0175
label: Human review
module: M11
parent: Process
constraints: A25, A26, A33
predicates: none
links:
  - BCSOR:054 BCSO:0172 | the review is performed by a human agent
  - BCSOR:053 BCSO:0174 | the reviewer must hold authority for the decision under review
  - BCSOR:059 BCSO:0179 | policy decides which inferences and actions require review
  - BCSOR:060 BCSO:0184 | the verdict and its rationale are recorded in a decision record
  - BCSOR:071 BCSO:0227 | review introduces a latency that must fit the decision horizon
---
# BCSO:0175 Human review

## 1. Identity
ID BCSO:0175, label Human review, module M11 Governance & Workflow, RC-3.0 parent Process.
RC-3.0 definition: "Review by an authorized human intended to verify, interpret, approve, modify, or reject an inference or proposed action."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process with a human agent participant, an input (an inference or proposed action) and an output (a verdict: approve, modify, reject, or interpret). Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance has a named reviewer, an item under review, and a verdict. Examples: an attending confirms a resident's massive transfusion activation; a radiologist reads an AI-flagged CT before the finding enters the record; a pharmacist verifies a weight-based heparin order.
- Override BCSO:0176: departs from a recommendation. A review may end in an override, but a review that approves is not one. Test: did the outcome depart from the default?
- Permission gate BCSO:0183: the automated control that blocks until a condition (often a completed review) holds. Test: is a human judging content, or is a rule checking a flag?
- Escalation BCSO:0177: transfers the item to a higher authority; review keeps it at the reviewer's level.
- Assessment BCSO:0187 (M12): evaluates the patient; review evaluates an inference or proposal about the patient.

## 4. Necessary conditions
- A human reviewer. Automated cross-checks are not human review.
- Authority to give the verdict. A reviewer without authority produces an opinion, not a review in this sense.
- Access to the basis of the item (inputs, rationale, uncertainty). Without it the reviewer cannot verify, only rubber-stamp; regulators treat independent reviewability of the basis as a condition of meaningful oversight [S1, high] [S2, high].
- A recorded verdict.

## 5. Required attributes
- `item_ref` (inference or proposed action), `reviewer_ref` (Agent), `reviewer_role_ref`, `authority_ref`, `basis_shown[]` (what the reviewer saw), `verdict` (approve, modify, reject, interpret), `rationale`, `started_at`, `completed_at` (A02).

## 6. Connections
- is_a Process (release parent, upper level).
- performed by (BCSOR:054) BCSO:0172 Agent: the attending emergency physician.
- authorized by (BCSOR:053) BCSO:0174 Authority: the attending role's authority to approve protocol activation.
- governed by (BCSOR:059) BCSO:0179 Policy: the policy that AI-generated findings require radiologist confirmation.
- recorded in (BCSOR:060) BCSO:0184 Decision record: verdict, basis seen, rationale.
- has latency (BCSOR:071) BCSO:0227 Latency: time from item available to verdict.
- Incoming: Permission gate BCSO:0183 may require its prior completion; Outcome assessment BCSO:0234 (M02) names it as reviewer (reviewed by).

## 7. Domain profile bindings
Not warranted: no clinical terminology code captures review of an inference as a process; regulatory texts describe it but do not supply codes.

## 8. Physiological exemplar
Not warranted: human review is a governance process with no physiological counterpart; the clinical workflow example is in field 12.

## 9. Failure and pathophysiology
Automation bias: reviewers accept automated output without independent verification, producing errors of commission (following wrong advice) and omission (missing what the system did not flag) [S3, moderate]. Review without basis (the reviewer sees only the conclusion) and review under time pressure degrade to approval. The structural failure is a review step that exists on paper but cannot change the outcome because the action has already executed. [authoring judgment]

## 10. Observables and measurement
Review latency (minutes), modification and rejection rate (proportion of items), and proportion of reviews in which the basis was opened are observable from logs [authoring judgment]. A modification rate near zero is consistent either with a very accurate source or with rubber-stamping, so it cannot be read alone [S3, moderate].

## 11. Temporal behaviour
Review takes time, and the item may become stale while it waits. In acute haemorrhage the decision horizon is minutes, and ATLS directs early activation of a massive transfusion protocol in patients likely to need it [S4, moderate]; using such pre-authorized protocol actions with retrospective review instead of prospective review for every step is an inference from that. [authoring judgment]

## 12. Clinical reasoning use
Question: has a qualified human, who saw the basis, approved this before it became authoritative? In the emergency department, a decision-support suggestion to activate massive transfusion (for example from an ABC score of 2 or more) is reviewed by the team leader, who also weighs mechanism, response to initial fluids and FAST findings [S5, moderate]. Ignoring the class means automated output becomes authoritative state silently, which A33 forbids.

## 13. Intervention and pharmacological evidence
Showing reviewers the reasoning and confidence behind automated advice, and training them on automation bias, are proposed mitigations; the evidence base is mainly observational and laboratory studies [Evidence: observational] [S3, moderate].

## 14. Non-biological realization
Code review before merge to a production branch, or a four-eyes approval of a high-value payment. Mapping kind: functional (same review role, different content); TM2 for workflow design, not for clinical safety claims. [authoring judgment]

## 15. Mathematical representation
A review is a map R: (item, basis, reviewer, t) → (verdict ∈ {approve, modify, reject, interpret}, item′, rationale, t′), with t′ − t the review latency. Review is effective for a class of items only if P(verdict ≠ approve | item wrong) is materially above P(verdict ≠ approve | item right); a review whose verdict is independent of item correctness adds latency without discrimination.

## 16. Parameters and ranges
Not warranted: review latencies and acceptable modification rates depend entirely on local workflow and item type, and no source supports a general range.

## 17. Computational realization
A `Review` task created by RT11 (monitor) when policy marks an item as review-required, held open as an obligation until a verdict is recorded. RT09 (assurance kernel) keeps the item non-authoritative until a verdict of approve or modify is logged by an agent whose role holds the needed authority. RT06 records the basis shown to the reviewer so that RT12 can later reconstruct what the reviewer knew. [authoring judgment]

## 18. Predicate roles
No release predicate names Human review in its source basis. P016 SafeAbstentionRequired names escalation, of which review is a common target, and P007 can require a completed review as a precondition through policy; both are indirect uses [S6, high].

## 19. Executable check
`complete_review(review)` refuses a verdict from an agent whose role lacks authority for the item, refuses a review with no record of the basis shown, refuses a verdict timestamped after the reviewed action executed when policy requires prospective review, and refuses a reviewer who is also the item's author when policy requires independence.

## 20. Falsifier
If, across audited items, reviewer verdicts are statistically independent of whether the item was later judged correct, the review step is not performing verification and this record's claim that it guards A33 is false for that workflow.

## 21. Competency questions
- Which items became authoritative without the review policy required?
- What did the reviewer see, and could they have detected the error?
- Does review latency fit the decision horizon for this action?

## 22. Axiom bindings
- A25 Authority before mutation: the reviewer's authority is checked before the item becomes authoritative.
- A26 Audit reconstructability: reviewer, verdict, basis and time are recorded.
- A33 No hidden semantic mutation: automated proposals reach authoritative state only through review where governance requires it.

## 23. Source register
- S1: European Union, 2024, Regulation (EU) 2024/1689 (Artificial Intelligence Act), Article 14, Human oversight.
- S2: US Food and Drug Administration, 2022, Clinical Decision Support Software: Guidance for Industry and Food and Drug Administration Staff, September 2022 (criterion on independent review of the basis).
- S3: Goddard K, Roudsari A and Wyatt JC, 2012, Automation bias: a systematic review of frequency, effect mediators, and mitigators, Journal of the American Medical Informatics Association 19(1):121 to 127.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock; page not verified; verified 2026-12-18.
- S5: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)?, Journal of Trauma 66(2):346 to 352.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007, P016.

## 24. Known gaps and limitations
The definition requires an "authorized human" but does not require that the reviewer saw the basis, so a rubber-stamp satisfies it; this record adds basis access as a necessary condition, which goes beyond the text inherited from RC-2.2. Outcome assessment BCSO:0234 (M02) uses BCSOR:055 reviewed by with this process as target, while the relation's range is agent, role, policy or authority; the release relation set has no "reviewed in" (item to review process) reading, which would fit better.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
