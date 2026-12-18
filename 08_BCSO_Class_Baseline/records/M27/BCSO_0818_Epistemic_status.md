---
id: BCSO:0818
label: Epistemic status
module: M27
parent: Information content entity
constraints: A12, A13, A26, A33, A35
predicates: P006
links:
  - BCSOR:103 BCSO:0812 | is about: the knowledge claim whose current standing it declares
  - BCSOR:101 BCSO:0101 | derived from: the appraised evidence set from which the standing is assigned
  - BCSOR:053 BCSO:0174 | authorized by: the authority entitled to assign or change status in an authoritative knowledge base
  - BCSOR:031 BCSO:0109 | has provenance: who assigned the status, when, on which evidence and by which method
  - BCSOR:060 BCSO:0182 | recorded in: the audit trail that keeps every earlier status recoverable
  - BCSOR:115 BCSO:0133 | gates: only claims whose status is supported or established may serve as rationale for a consequence-bearing intervention
---
# BCSO:0818 Epistemic status

## 1. Identity
ID BCSO:0818, label Epistemic status, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 2).
Definition: "An information content entity declaring a knowledge claim's current standing, such as conjectured, supported, established, contested, refuted, superseded or retracted."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a declaration attached to a claim, time-indexed and assigned by a holder. It is not a property of the world and not a quality of the evidence; it is the holder's current verdict on the claim's standing. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance: "claim 'drotrecogin alfa (activated) reduces 28-day mortality in severe sepsis': status refuted since 2011, previously supported (2001), assigned by the sepsis knowledge base editors on PROWESS-SHAM."
- Uncertainty BCSO:0104: the size of doubt (a confidence interval, a probability). Status is categorical standing; a claim can be established with residual uncertainty, or contested with narrow intervals on both sides.
- Evidence quality BCSO:0102 and GRADE certainty: a judgment about the body of evidence; status is the judgment about the claim. Low-certainty evidence usually yields "supported" or "conjectured", but the two are recorded separately.
- Evidence sufficiency BCSO:0103: whether evidence suffices for a given use; status is use-independent.
- Diagnostic confidence BCSO:0125: confidence in one patient's diagnosis, a quality; status applies to general claims.
- Knowledge claim BCSO:0812: what the status is about; the claim's proposition does not change when its status does.

## 4. Necessary conditions
- A target knowledge claim.
- A value from a declared, ordered vocabulary (conjectured, supported, established, contested, refuted, superseded, retracted, or a profile's equivalent).
- A time of assignment and an assigning holder. Without the time index the status cannot be "current"; without the holder it is no one's verdict.

## 5. Required attributes
- `status_id`, `claim_ref`, `value` (from the declared vocabulary), `vocabulary_ref` and version, `assigned_by`, `assigned_at` (A02), `valid_from` and `valid_to`, `basis_refs[]` (evidence or event that triggered the assignment), `previous_status_ref`, `kb_version`, `reason` (free text plus code: new evidence, replication failure, source retracted, superseded by revised claim).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0812 Knowledge claim: the claim whose standing is declared.
- derived from (BCSOR:101) BCSO:0101 Evidence set: the appraised evidence on which the status rests.
- authorized by (BCSOR:053) BCSO:0174 Authority: who may change the authoritative status.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: assigner, time, method, basis.
- recorded in (BCSOR:060) BCSO:0182 Audit trail: earlier statuses stay recoverable.
- gates (BCSOR:115) BCSO:0133 Intervention: status gates which claims may justify an action.
- Incoming (by reading): BCSO:0813 Knowledge update changes statuses; BCSO:0821 Falsification test and BCSO:0837 Replication attempt supply the evidence that moves them.

## 7. Domain profile bindings
Not warranted: no external terminology standardizes a claim-status vocabulary that matches this class; GRADE grades evidence certainty, not claim standing, and publication retraction notices cover only articles.

## 8. Physiological exemplar
Drotrecogin alfa (activated) in severe sepsis. PROWESS (2001) randomized 1,690 patients and reported 28-day mortality of 30.8 percent with placebo versus 24.7 percent with the drug [S3, high]; the claim of mortality benefit was assigned "supported" and the drug was licensed. PROWESS-SHAM (2012), in 1,697 patients with septic shock, found 28-day mortality of 26.4 percent with the drug versus 24.2 percent with placebo (relative risk 1.09, 95% CI 0.92 to 1.28) [S4, high], and the drug was withdrawn from the market in 2011 when these results became known [S4, moderate]. The claim's status moved from supported to contested to refuted; the proposition itself never changed. In the shock exemplar, trials by one investigator on hydroxyethyl starch were retracted; the claims resting on them became "retracted-basis" and the meta-analytic claim of harm became established [S6, high].

## 9. Failure and pathophysiology
Status fails by staleness (a claim still marked established after refutation), by silent mutation (status changed without authority or provenance), by collapse (contested or unknown recorded as established or as false, which A12 forbids), and by conflation with evidence certainty (high-certainty evidence about a narrow question read as an established general claim). Truth-maintenance systems were built to propagate such changes to dependent conclusions [S1, high]; without propagation, conclusions derived from a refuted claim stay in use. [authoring judgment] on the failure taxonomy.

## 10. Observables and measurement
Status is declared, not measured. What can be measured is its currency: time since last review, number of claims whose basis includes a retracted source, and agreement between independent assessors assigning status to the same claims. Certainty of the evidence, which informs but does not fix status, is graded by GRADE domains [S5, high]. [authoring judgment] on currency metrics.

## 11. Temporal behaviour
Piecewise constant: a status holds from one assignment to the next. Transitions are events (new trial, failed replication, retraction notice). Drotrecogin alfa held "supported" for about a decade before refutation [S3, high] [S4, high]. A status may also decay to "needs review" by policy when no surveillance has occurred within a declared interval. [authoring judgment]

## 12. Clinical reasoning use
Question: is this claim currently held, contested or withdrawn, and since when? The error from ignoring status is acting on a refuted or retracted claim, as continued use of starch solutions in shock after the harm evidence and retractions would be [S6, high].

## 13. Intervention and pharmacological evidence
Drotrecogin alfa in septic shock did not reduce 28-day mortality versus placebo [Evidence: RCT] [S4, high]; the status change is the record of that refutation. Status itself is not an intervention and has no pharmacology. [authoring judgment]

## 14. Non-biological realization
A belief-state label on a stored fact in a truth-maintenance system (in or out, with justifications) [S1, high]; a status field on a knowledge-graph assertion (asserted, deprecated, retracted); in belief revision, the outcome of expansion, contraction or revision of a belief set [S2, high]. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Status σ(κ, t) ∈ S, where S = {conjectured, supported, established, contested, refuted, superseded, retracted} with partial order on evidential strength for the first three and terminal states for the last three. σ is a piecewise-constant function of time; each change is an event e = ⟨κ, σ_old, σ_new, t, authority, basis⟩. Use rule: usable(κ, t) ⇔ σ(κ, t) ∈ {supported, established}. [authoring judgment]

## 16. Parameters and ranges
- PROWESS 28-day mortality, placebo vs drotrecogin alfa | m_PROWESS | 0.308 vs 0.247 | proportion | [S3, high]
- PROWESS-SHAM relative risk of 28-day death, drug vs placebo | RR_PROWESS_SHAM | 1.09 (0.92 to 1.28) | ratio | [S4, high]
- maximum interval before an unreviewed status reverts to "needs review" | T_status_review | profile-defined | months | [authoring judgment]

## 17. Computational realization
A `ClaimStatus` event in RT06 (event-sourced state store), attached to a claim in the knowledge base resolved by RT03 (ontology and profile resolver). RT05 (semantic validator) refuses values outside the declared vocabulary and status changes without basis; RT09 (assurance kernel) refuses refuted, superseded or retracted claims as support for an action and propagates status changes to dependent claims; RT12 replays the status a decision relied on. [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient: takes status as an input; a claim whose status is refuted, superseded or retracted cannot make evidence sufficient for any use, and "contested" requires the profile's conflict policy. P006's source basis names BCSO:0101, not this class; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_status(s)` requires claim reference, value from the declared vocabulary, assigner, time and basis. It refuses a value not in the vocabulary, refuses a status change with no basis or no authority, refuses a transition out of "retracted" without a new claim, and refuses use of a claim whose current status is refuted or retracted as rationale for an action.

## 20. Falsifier
If knowledge bases that tracked claim status explicitly showed no fewer decisions resting on refuted or retracted claims than those that did not, the class would add no protective value.

## 21. Competency questions
- What is the current status of claim X, and what was it on date t?
- Which claims changed status because source Y was retracted?
- Which active decision rules rest on a claim that is now contested?

## 22. Axiom bindings
- A12 Uncertainty explicitness: contested and unknown standing are never collapsed into established or false.
- A13 Provenance requirement: each status carries its basis and assigner.
- A26 Audit reconstructability: the status in force at each decision is reconstructable.
- A33 No hidden semantic mutation: status in an authoritative knowledge base changes only under authority.
- A35 Version provenance: status is tied to a knowledge-base version.

## 23. Source register
- S1: Doyle J, 1979, A truth maintenance system, Artificial Intelligence 12(3):231 to 272.
- S2: Alchourrón CE, Gärdenfors P and Makinson D, 1985, On the logic of theory change: partial meet contraction and revision functions, Journal of Symbolic Logic 50(2):510 to 530.
- S3: Bernard GR et al., 2001, Efficacy and safety of recombinant human activated protein C for severe sepsis, New England Journal of Medicine 344(10):699 to 709.
- S4: Ranieri VM et al., 2012, Drotrecogin alfa (activated) in adults with septic shock, New England Journal of Medicine 366(22):2055 to 2064.
- S5: Guyatt GH et al., 2008, GRADE: an emerging consensus on rating quality of evidence and strength of recommendations, BMJ 336(7650):924 to 926.
- S6: Zarychanski R et al., 2013, Association of hydroxyethyl starch administration with mortality and acute kidney injury in critically ill patients requiring volume resuscitation: a systematic review and meta-analysis, JAMA 309(7):678 to 688.

## 24. Known gaps and limitations
Release finding: the definition's list mixes evidential grades (conjectured, supported, established) with lifecycle states (superseded, retracted); a profile may need two fields, which the class allows but does not say. There is no "has status" relation from Knowledge claim BCSO:0812 to this class; this record uses BCSOR:103 is about from the status side (wanted relation: has epistemic status / status of). BCSOR:115 gates is defined from a check to an action; a status is the input of the check rather than the check itself, so the gate link is a slight stretch. The Tier 1 claim record names this class as a wanted link (BCSO:0812 field 24); the lead adds it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
