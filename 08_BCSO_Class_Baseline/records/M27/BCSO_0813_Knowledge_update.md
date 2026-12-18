---
id: BCSO:0813
label: Knowledge update
module: M27
parent: Process
constraints: A13, A26, A33, A35
predicates: P014
links:
  - BCSOR:034 BCSO:0812 | updates belief in: the process adds, revises, supersedes or retracts knowledge claims
  - BCSOR:020 BCSO:0100 | responds to: new evidence, or a detected error such as a retracted source
  - BCSOR:105 BCSO:0816 | triggered by: a verified safety signal can trigger an update of claims about an intervention
  - BCSOR:053 BCSO:0174 | authorized by: the authority entitled to change the knowledge base's authoritative state
  - BCSOR:060 BCSO:0182 | recorded in: the audit trail that keeps superseded and retracted versions recoverable
  - BCSOR:064 BCSO:0672 | maps to: at the level of one agent's parameters, a knowledge update corresponds to learning
---
# BCSO:0813 Knowledge update

## 1. Identity
ID BCSO:0813, label Knowledge update, module M27 Knowledge Generation & Learning Systems, release parent Process (RC-3.0 draft, Tier 1).
Definition: "A process that adds, revises, supersedes or retracts knowledge claims in a knowledge base in response to new evidence or detected error."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process acting on an information artifact (a knowledge base), changing which claims it holds and with what status. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
Operations: add (new claim), revise (change scope, certainty or content), supersede (replace with a successor, keeping lineage), retract (withdraw because the basis was wrong or fraudulent). Instances: a guideline revision, a living-review update, a retraction propagated to a clinical knowledge base, a fine-tune or unlearning step in a model.
- Diagnostic revision BCSO:0132: revises beliefs about one case; knowledge update revises general claims.
- Learning (BCSO:0672, M23): a lasting change in a system's representations or policy from experience. A knowledge update to an explicit knowledge base is a governed, auditable form; learning inside a model's weights is often neither.
- Semantic drift BCSO:0215: unplanned change of meaning; an update is an explicit, recorded change.
- Override BCSO:0176: a case-level departure; leaves the knowledge base unchanged.

## 4. Necessary conditions
- A knowledge base holding claims.
- A trigger: new evidence or detected error.
- A change to at least one claim (add, revise, supersede, retract). Re-reading without change is review, not update.

## 5. Required attributes
- `update_id`, `kb_version_before` and `after`, `operation` per claim, `claim_refs[]`, `trigger_ref` (evidence or error report), `rationale`, `authorized_by` (A25, A33), `effective_at` (A02), `propagation_targets` (dependent rules, models, order sets), `audit_ref`.

## 6. Connections
- is_a Process (release parent, upper level).
- updates belief in (BCSOR:034) BCSO:0812 Knowledge claim.
- responds to (BCSOR:020) BCSO:0100 Evidence item.
- triggered by (BCSOR:105) BCSO:0816 Safety signal.
- authorized by (BCSOR:053) BCSO:0174 Authority.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.
- maps to (BCSOR:064) BCSO:0672 Learning.

## 7. Domain profile bindings
Not warranted: knowledge-base change operations have no clinical terminology code; implementations use versioning standards (for example W3C PROV for lineage) that belong in a technical profile.

## 8. Physiological exemplar
Hydroxyethyl starch (HES) for resuscitation in shock: widely used, partly on evidence later found fraudulent, with dozens of one investigator's papers retracted [S1, moderate]. Large trials then showed harm: in 6S, HES 130/0.42 versus Ringer's acetate in severe sepsis raised 90-day mortality (51 versus 43 percent) and renal replacement therapy [S2, high]; in CHEST, HES 130/0.4 versus saline in ICU patients did not reduce mortality and increased renal replacement therapy [S3, high]. A meta-analysis that excluded the retracted trials found increased mortality and kidney injury [S4, high]. The knowledge was updated: the claim "HES is a safe resuscitation fluid" was retracted and superseded by "HES should not be used for resuscitation in sepsis", now a guideline recommendation [S5, high], and European regulators restricted and later suspended HES solutions [S6, moderate].

## 9. Failure and pathophysiology
Updates fail by lag (practice keeps old claims for years), by incomplete propagation (a retracted claim still drives an order set or a model's training data), by silent mutation (change without authority or record), and by over-revision on weak evidence. [authoring judgment] Belief-revision theory requires minimal change and consistency after revision [S7, high]; real knowledge bases also need provenance so dependent conclusions can be found and revisited. [authoring judgment]

## 10. Observables and measurement
Time from triggering evidence to update, number of dependent artifacts updated, residual use of retracted claims, version diffs. [authoring judgment]

## 11. Temporal behaviour
Episodic (guideline cycles of years), continuous (living guidelines and reviews), or emergency (safety communications within days). The HES update took about a decade from the first large harm trials to regulatory suspension [S6, moderate].

## 12. Clinical reasoning use
Question: has what we hold to be true about this changed, and has the change reached every rule, order set and model that depends on it? The error from ignoring the class is continuing a practice after its evidence was overturned. [authoring judgment]

## 13. Intervention and pharmacological evidence
The HES update rests on RCT evidence of harm [Evidence: RCT] [S2, high] [S3, high] and on guideline recommendations against use in sepsis [Evidence: guideline] [S5, high].

## 14. Non-biological realization
A knowledge-graph edit with provenance; retraining or fine-tuning a model on corrected data; machine unlearning to remove a withdrawn source; a configuration rollout of updated policy rules. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
KB_{v+1} = U(KB_v, e, op) with op ∈ {add, revise, supersede, retract}; AGM-style postulates for revision KB * φ: success (φ ∈ KB * φ), consistency (if φ consistent), minimal change [S7, high]. Lineage: each claim κ has supersedes(κ) and status history; dependency closure D(κ) lists artifacts to revisit on change. [authoring judgment]

## 16. Parameters and ranges
- 6S 90-day mortality, HES 130/0.42 vs Ringer's acetate | m_6S | 0.51 vs 0.43 | proportion | [S2, high]
- 6S relative risk of death at 90 days | RR_6S | 1.17 (1.01 to 1.36) | ratio | [S2, high]
- maximum interval between scheduled updates for a living guideline | T_review | profile-defined | months | [authoring judgment]

## 17. Computational realization
An `Update` transaction on the knowledge base in RT03 (ontology and profile resolver): it creates a new version, never edits in place, and records operation, trigger, rationale and authority in RT06 (event-sourced state store). RT09 (assurance kernel) refuses unauthorized authoritative changes (A33); RT11 (monitor) walks the dependency closure to open revalidation obligations for rules and models that used changed claims; RT12 can reconstruct any earlier version (P014). [authoring judgment]

## 18. Predicate roles
- P014 VersionClosed: after an update, decisions must still resolve which knowledge-base version they used; the update produces the new version identifiers and lineage P014 checks. P014 does not name BCSO:0813 in its source basis; the binding is by role. [authoring judgment]

## 19. Executable check
`apply_update(u)` requires before-version, operations, trigger, rationale and authority. It refuses an in-place edit that destroys the prior version, refuses a retraction that does not list dependent artifacts, and refuses an authoritative change without the required authority.

## 20. Falsifier
If knowledge bases updated without versioning, triggers and dependency propagation showed no more residual use of overturned claims than those with them, the process requirements here would be unnecessary.

## 21. Competency questions
- What changed in the knowledge base between versions v and v+1, and why?
- Which rules, order sets or models depend on a retracted claim?
- Who authorized the change, and when did it take effect?

## 22. Axiom bindings
- A13 Provenance requirement: each change carries its trigger and source.
- A26 Audit reconstructability: who changed what, when and why is reconstructable.
- A33 No hidden semantic mutation: automated proposals do not silently change authoritative claims.
- A35 Version provenance: prior versions remain identifiable.

## 23. Source register
- S1: Wise J, 2013, Boldt: the great pretender, BMJ 346:f1738.
- S2: Perner A et al., 2012, Hydroxyethyl starch 130/0.42 versus Ringer's acetate in severe sepsis, New England Journal of Medicine 367(2):124 to 134.
- S3: Myburgh JA et al., 2012, Hydroxyethyl starch or saline for fluid resuscitation in intensive care, New England Journal of Medicine 367(20):1901 to 1911.
- S4: Zarychanski R et al., 2013, Association of hydroxyethyl starch administration with mortality and acute kidney injury in critically ill patients requiring volume resuscitation: a systematic review and meta-analysis, JAMA 309(7):678 to 688.
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: European Medicines Agency, 2013 to 2022, Hydroxyethyl starch (HES) containing medicinal products: referral outcomes and suspension of marketing authorisations, ema.europa.eu; dates to confirm.
- S7: Alchourrón CE, Gärdenfors P and Makinson D, 1985, On the logic of theory change: partial meet contraction and revision functions, Journal of Symbolic Logic 50(2):510 to 530.

## 24. Known gaps and limitations
Release finding: Knowledge base version BCSO:0826 and Epistemic status BCSO:0818 are Tier 2, though every update produces a version and changes a status (wanted links: BCSOR:101 derivation of BCSO:0826; status as BCSO:0818, Tier 2). Knowledge implementation BCSO:0827 (Tier 2) is the downstream propagation (wanted link: BCSOR:044 precedes BCSO:0827, Tier 2). BCSOR:034 "updates belief in" is defined from evidence to a belief; using it from a process is a slight stretch. Mapping to BCSO:0672 Learning uses BCSOR:064, a translation relation, because no "is a kind of at another level" relation exists.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
