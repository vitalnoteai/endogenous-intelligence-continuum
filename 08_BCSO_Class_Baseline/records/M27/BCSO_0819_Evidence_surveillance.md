---
id: BCSO:0819
label: Evidence surveillance
module: M27
parent: BCSO:0801
constraints: A12, A13, A26, A35
predicates: P017
links:
  - BCSOR:112 BCSO:0812 | tests: whether current knowledge claims and their scope still hold against newly available evidence
  - BCSOR:105 BCSO:0813 | triggers: material new evidence triggers a knowledge update of the affected claims
  - BCSOR:105 BCSO:0841 | triggers: an update of the systematic review that supports a living recommendation
  - BCSOR:101 BCSO:0816 | derivation of: the monitored evidence stream is the input from which safety signals are derived
  - BCSOR:093 BCSO:0273 | uses decision rule: prespecified criteria deciding whether new evidence is material enough to trigger re-evaluation
  - BCSOR:001 BCSO:0828 | part of: the afferent arm of the learning cycle that brings new evidence back to the knowledge base
---
# BCSO:0819 Evidence surveillance

## 1. Identity
ID BCSO:0819, label Evidence surveillance, module M27 Knowledge Generation & Learning Systems, release parent BCSO:0801 Surveillance (RC-3.0 draft, Tier 2).
Definition: "A process continuously monitoring newly available evidence to determine whether knowledge claims or recommendations require update."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process, ongoing and repeated: search or receive, screen, appraise, decide whether to trigger an update. The parent Surveillance (BCSO:0801) is defined as monitoring of "a population's health events"; evidence surveillance monitors publications, trial registries and data streams, not health events, so the parent fits by form (ongoing systematic collection linked to action) but not by object. [authoring judgment]

## 3. Scope and distinctions
Instances: the monthly search and screen behind a living systematic review; a living guideline panel's watch on new trials; a knowledge-base team's feed of retraction notices; a monitor over registry results for a deployed prediction model's target population.
- Post-deployment surveillance (BCSO:0834, Tier 2): monitors an intervention's effects and harms in routine use; evidence surveillance monitors the evidence base about claims. The first produces evidence; the second watches for it.
- Surveillance BCSO:0801: population health events; the parent.
- Systematic review BCSO:0841: a planned, bounded synthesis; surveillance decides when the next one, or an update, is needed.
- Knowledge update BCSO:0813: the change itself; surveillance only decides that a change is required.
- Monitoring of a patient (RT11): watches one system's state, not the literature.

## 4. Necessary conditions
- A set of watched claims or recommendations with declared scope.
- A continuing or periodic intake of newly available evidence.
- A declared rule for when new evidence is material. Without the rule, surveillance either never triggers or triggers on everything.

## 5. Required attributes
- `surveillance_id`, `watched_claims[]` or `watched_recommendations[]`, `sources` (databases, registries, retraction feeds, data streams), `search_strategy` and version, `frequency` or event-driven trigger, `materiality_rule`, `last_run_at` (A02), `items_screened`, `items_material[]`, `triggered_updates[]`, `responsible_role`, `status` (active, paused, retired).

## 6. Connections
- is_a BCSO:0801 Surveillance (release parent, Tier 2).
- tests (BCSOR:112) BCSO:0812 Knowledge claim: each run checks whether watched claims still hold.
- triggers (BCSOR:105) BCSO:0813 Knowledge update: material evidence starts an update.
- triggers (BCSOR:105) BCSO:0841 Systematic review: an update of the review behind a recommendation.
- derivation of (BCSOR:101) BCSO:0816 Safety signal: signals are derived from the monitored stream (the wanted link named in BCSO:0816 field 24).
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: the materiality rule.
- part of (BCSOR:001) BCSO:0828 Learning cycle: the afferent arm.

## 7. Domain profile bindings
Not warranted: living-review and living-guideline methods are described in methods papers, not in a terminology with a code that matches this process cleanly.

## 8. Physiological exemplar
A living claim "tranexamic acid within 3 hours reduces death due to bleeding in adult trauma patients" rests on CRASH-2 [S5, high]. Surveillance picked up HALT-IT, a trial in about 12,000 patients with gastrointestinal bleeding, which found no reduction in death due to bleeding and more venous thromboembolic events with tranexamic acid [S4, moderate]. The materiality rule judged it outside the trauma claim's scope: it did not change the trauma claim's status, but it added a counterexample bounding any extension of the claim to non-traumatic haemorrhage. [authoring judgment] on the triage decision.

## 9. Failure and pathophysiology
Surveillance fails by not running (reviews go stale: in one survival analysis the median time before a systematic review needed updating was about 5.5 years, and a quarter needed it within about 2 years [S3, moderate]), by a search that misses the evidence that matters, by an over-sensitive rule that floods panels with immaterial updates, and by scope errors (treating out-of-scope evidence as refuting, as would happen if HALT-IT were read as refuting CRASH-2). [authoring judgment] on the failure taxonomy.

## 10. Observables and measurement
Runs completed against schedule, items screened, items judged material, time from publication of a material study to its incorporation, and recall of the search against a reference set. Living systematic reviews report search frequency and incorporation time [S1, high]. [authoring judgment] on recall as a metric.

## 11. Temporal behaviour
Continuous or periodic; living reviews commonly search monthly and living guidelines update recommendations when the evidence changes them [S1, moderate] [S2, moderate]. Latency is the interval from evidence availability to trigger. Surveillance has no natural end; it is retired when the question is settled or no longer relevant. [authoring judgment]

## 12. Clinical reasoning use
Question: has anything appeared since this recommendation was written that should change it? The error from ignoring the class is practising on a stale claim, the failure that motivated living reviews [S1, high].

## 13. Intervention and pharmacological evidence
Tranexamic acid in gastrointestinal bleeding did not reduce death due to bleeding [Evidence: RCT] [S4, moderate]; surveillance is what brings such a result to the trauma claim's owners. Surveillance itself has no pharmacology. [authoring judgment]

## 14. Non-biological realization
Continuous literature and data monitoring for an AI knowledge base: a feed of new papers and retraction notices screened against stored claims, or a monitor that re-evaluates a deployed policy when new benchmark results appear. Mapping kind: functional; TM1. [authoring judgment]

## 15. Mathematical representation
At each run t: intake E_t (new items since t−1); screen s: E_t → relevant subset R_t; materiality m: R_t × κ → {immaterial, bounding, material}; trigger τ_t = {κ : ∃ e ∈ R_t, m(e, κ) = material}. Staleness of κ at t = t − last_run(κ). [authoring judgment]

## 16. Parameters and ranges
- median time before a systematic review needs updating | T_SR_survival | about 5.5 | years | [S3, moderate]
- search interval of a living systematic review | T_LSR_search | about 1 | months | [S1, moderate]
- maximum allowed staleness of a watched claim | T_stale_max | profile-defined | months | [authoring judgment]

## 17. Computational realization
A scheduled `EvidenceWatch` job: RT11 (monitor) runs the search and screen and raises triggers; RT05 (semantic validator) checks that each trigger names the watched claim and the evidence item; RT06 (event-sourced state store) records each run so staleness is computable; triggered updates go to the knowledge-update workflow under authority. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired: material new evidence is one of P017's reopening conditions; evidence surveillance produces that condition. P017's source basis names BCSO:0150, BCSO:0114 and BCSO:0437, not this class; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_surveillance(s)` requires watched claims, sources, frequency or trigger, materiality rule and last run time. It refuses a surveillance record with no materiality rule, flags a watched claim whose staleness exceeds the profile maximum, and refuses a trigger that names no evidence item.

## 20. Falsifier
If recommendations maintained under explicit evidence surveillance were found no more current, or no less often contradicted by available evidence, than recommendations updated on a fixed multi-year cycle, the class would not be doing work.

## 21. Competency questions
- When was claim X last checked against new evidence, and what was found?
- Which new studies were judged material, and which updates did they trigger?
- Which watched claims are overdue for surveillance?

## 22. Axiom bindings
- A12 Uncertainty explicitness: an unchecked claim is marked stale, not silently current.
- A13 Provenance requirement: each trigger cites the evidence and the run.
- A26 Audit reconstructability: runs, screens and decisions are reconstructable.
- A35 Version provenance: surveillance names the knowledge-base and search-strategy versions it ran against.

## 23. Source register
- S1: Elliott JH et al., 2014, Living systematic reviews: an emerging opportunity to narrow the evidence-practice gap, PLoS Medicine 11(2):e1001603.
- S2: Akl EA et al., 2017, Living systematic reviews: 4. Living guideline recommendations, Journal of Clinical Epidemiology 91:47 to 53.
- S3: Shojania KG et al., 2007, How quickly do systematic reviews go out of date? A survival analysis, Annals of Internal Medicine 147(4):224 to 233.
- S4: HALT-IT Trial Collaborators, 2020, Effects of a high-dose 24-h infusion of tranexamic acid on death and thromboembolic events in patients with acute gastrointestinal bleeding (HALT-IT): an international randomised, double-blind, placebo-controlled trial, Lancet 395(10241):1927 to 1936.
- S5: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.

## 24. Known gaps and limitations
Release finding: the parent Surveillance BCSO:0801 is defined for "a population's health events"; evidence surveillance watches evidence, so either BCSO:0801's definition should be widened to "events or information" or this class should sit under Process with a "kind of monitoring" note. The same tension applies to BCSO:0834. The link to BCSO:0816 uses BCSOR:101 derivation of, whose domain is an information artifact or observation act; a surveillance run is a process containing observation acts, so the use is a slight stretch (it is the reading BCSO:0816 asked for). Wanted relation: "monitors" from a surveillance process to the claims or data it watches; BCSOR:112 tests is used instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
