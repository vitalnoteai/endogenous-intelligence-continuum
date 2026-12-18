---
id: BCSO:0812
label: Knowledge claim
module: M27
parent: Information content entity
constraints: A10, A13, A14, A31, A35
predicates: P006
links:
  - BCSOR:101 BCSO:0101 | derived from: the evidence set on which the claim rests
  - BCSOR:031 BCSO:0109 | has provenance: who asserted it, when, from which sources, in which knowledge-base version
  - BCSOR:032 BCSO:0104 | has uncertainty: the certainty or confidence attached to the claim
  - BCSOR:066 BCSO:0213 | has boundary condition: the declared scope (population, setting, time, intervention details) in which it holds
  - BCSOR:044 BCSO:0113 | follows: a hypothesis becomes a claim when evidence leads an agent or knowledge base to accept it
  - BCSOR:067 BCSO:0212 | has counterexample: cases or studies that contradict the claim and bound its scope
---
# BCSO:0812 Knowledge claim

## 1. Identity
ID BCSO:0812, label Knowledge claim, module M27 Knowledge Generation & Learning Systems, release parent Information content entity (RC-3.0 draft, Tier 1).
Definition: "An information content entity asserting a proposition as held by an agent or knowledge base, with declared scope, supporting evidence, epistemic status and provenance."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a proposition plus the metadata that make it usable (scope, evidence, status, provenance). It is the unit a knowledge base stores and revises. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance: "In adult trauma patients with, or at risk of, significant bleeding, tranexamic acid 1 g IV over 10 min then 1 g over 8 h, started within 3 h of injury, reduces death due to bleeding; status established; evidence CRASH-2; certainty high."
- Hypothesis BCSO:0113: a proposition under test, not yet accepted. A claim is accepted by some agent or knowledge base; it can revert to a hypothesis when contested.
- Evidence item BCSO:0100 and Evidence set BCSO:0101: what supports the claim; kept separate (A10).
- Diagnosis BCSO:0124: a claim about one patient; knowledge claims are general within a scope.
- Causal effect estimate BCSO:0262: a number from a study; a claim may assert it, with scope and status.
- Safety signal BCSO:0816: a hypothesis of harm, before verification.

## 4. Necessary conditions
- A proposition.
- A holder (agent or knowledge base) that asserts it.
- Declared scope, supporting evidence, epistemic status and provenance. Without scope the claim is unbounded; without provenance it cannot be audited or retracted.

## 5. Required attributes
- `claim_id`, `proposition` (structured, for example subject-predicate-object with qualifiers), `holder`, `scope` (population, setting, intervention, comparator, outcome, horizon), `evidence_refs[]`, `epistemic_status` (conjectured, supported, established, contested, refuted, superseded, retracted), `certainty` (for example GRADE high to very low), `provenance` (asserted_by, asserted_at, sources, method), `kb_version`, `supersedes` / `superseded_by`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- derived from (BCSOR:101) BCSO:0101 Evidence set.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.
- follows (BCSOR:044) BCSO:0113 Hypothesis.
- has counterexample (BCSOR:067) BCSO:0212 Counterexample.
- Incoming: BCSO:0813 Knowledge update changes claims; BCSO:0817 Study produces evidence for them.

## 7. Domain profile bindings
A nanopublication (assertion graph, provenance graph, publication-info graph) is a clean structural match for one claim in a semantic-web profile [S1, moderate]. Certainty grading binds to GRADE in a guideline profile [S2, high].

## 8. Physiological exemplar
CRASH-2 randomized 20,211 adult trauma patients with, or at risk of, significant bleeding to tranexamic acid or placebo: all-cause death at 28 days 14.5 versus 16.0 percent (relative risk 0.91, 95% CI 0.85 to 0.97), and death due to bleeding 4.9 versus 5.7 percent (relative risk 0.85, 0.76 to 0.96) [S3, high]. An exploratory analysis found benefit when given within 3 hours and possible harm when given later [S4, moderate], so the claim's scope includes the time window. Haemorrhage control and blood-product resuscitation for class III to IV shock are established claims with guideline status [S5, high].

## 9. Failure and pathophysiology
Claims fail by scope creep (applied outside the population or time window), by provenance loss (cannot be traced or retracted when a source is withdrawn), by stale status (still "established" after refutation), and by conflation with evidence. The hydroxyethyl starch story shows the cost: fraudulent and retracted trials had supported starch use in shock until large trials and a meta-analysis excluding the retracted work showed harm [S6, high]. [authoring judgment] on the general failure taxonomy.

## 10. Observables and measurement
Epistemic status and certainty are declared, not measured; certainty is graded by a declared method (GRADE: risk of bias, inconsistency, indirectness, imprecision, publication bias) [S2, high]. Claims can be audited for evidence currency and citation of retracted sources. [authoring judgment]

## 11. Temporal behaviour
A claim has a validity interval in a knowledge base: asserted at t₀, possibly superseded or retracted at t₁. Decisions must cite the claim version current at decision time. [authoring judgment]

## 12. Clinical reasoning use
Question: what do we currently hold to be true about this, within which scope, on what evidence and how certainly? The error from ignoring the class is acting on a proposition whose scope does not cover the patient or whose status has changed, as with the 3-hour window for tranexamic acid [S4, moderate].

## 13. Intervention and pharmacological evidence
Tranexamic acid within 3 h of injury in bleeding trauma patients reduces death due to bleeding [Evidence: RCT] [S3, high]. Hydroxyethyl starch is not recommended for fluid resuscitation in sepsis or septic shock [Evidence: guideline] [S7, high]; this claim superseded an earlier practice claim.

## 14. Non-biological realization
A versioned assertion or triple in an AI knowledge store with source and confidence; a fact in a retrieval-augmented agent's corpus with provenance and a retraction flag. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
Claim κ = ⟨φ, holder, scope Σ, E, status s ∈ S, certainty c, prov, v⟩ where φ is a proposition, E ⊆ evidence items, S the ordered status set, v the knowledge-base version. Applicability to case x: applies(κ, x) ⇔ x ∈ Σ ∧ s ∈ {supported, established} at decision time. [authoring judgment]

## 16. Parameters and ranges
- CRASH-2 all-cause 28-day mortality relative risk, tranexamic acid vs placebo | RR_all | 0.91 (0.85 to 0.97) | ratio | [S3, high]
- CRASH-2 death due to bleeding relative risk | RR_bleed | 0.85 (0.76 to 0.96) | ratio | [S3, high]
- tranexamic acid time window in the claim's scope | t_window | within 3 | hours from injury | [S4, moderate]

## 17. Computational realization
A `KnowledgeClaim` record in a versioned knowledge base held by RT03 (ontology and profile resolver), each with provenance and status. RT05 (semantic validator) refuses to apply a claim to a case outside its scope; RT09 (assurance kernel) refuses claims with status refuted, superseded or retracted as support for an action; RT12 replays which claim versions a decision used (P014). [authoring judgment]

## 18. Predicate roles
- P006 EvidenceSufficient: a claim is the use-level unit whose evidence P006 checks for scope, freshness, provenance and uncertainty before the claim may support a decision. P006 does not name BCSO:0812 in its source basis; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_claim(k)` requires proposition, holder, scope, at least one evidence reference, status and provenance. It refuses a claim with no evidence or provenance, refuses use of a retracted or superseded claim as current, and refuses application to a case outside the declared scope without an override.

## 20. Falsifier
If knowledge bases that stored claims without scope, status and provenance were as reliable in decisions (no more use of retracted or out-of-scope claims) as those that did, the required metadata of this class would be unnecessary.

## 21. Competency questions
- What does the knowledge base hold about X, within which scope, on what evidence, and how certainly?
- Is the claim current, or superseded or retracted, and since when?
- Does it apply to this case?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the claim is stored separately from its evidence.
- A13 Provenance requirement: claims used for high-consequence inference carry provenance.
- A14 Causal-claim burden: causal claims name the model or study design behind them.
- A31 Boundary-condition obligation: claims declare their scope.
- A35 Version provenance: the claim version used in a decision is recoverable.

## 23. Source register
- S1: Groth P, Gibson A and Velterop J, 2010, The anatomy of a nanopublication, Information Services and Use 30(1-2):51 to 56.
- S2: Guyatt GH et al., 2008, GRADE: an emerging consensus on rating quality of evidence and strength of recommendations, BMJ 336(7650):924 to 926.
- S3: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S4: CRASH-2 collaborators, 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771):1096 to 1101.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition; shock chapter; edition and page to confirm.
- S6: Zarychanski R et al., 2013, Association of hydroxyethyl starch administration with mortality and acute kidney injury in critically ill patients requiring volume resuscitation: a systematic review and meta-analysis, JAMA 309(7):678 to 688.
- S7: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: Epistemic status BCSO:0818 is Tier 2 although the definition requires it (wanted link: BCSOR:117 or BCSOR:031-like "has status" to BCSO:0818, Tier 2); status is an attribute here. Knowledge base version BCSO:0826 is Tier 2 (wanted link: BCSOR:118 member of BCSO:0826, Tier 2). There is no "supersedes" relation; supersession is an attribute and an event of BCSO:0813.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
