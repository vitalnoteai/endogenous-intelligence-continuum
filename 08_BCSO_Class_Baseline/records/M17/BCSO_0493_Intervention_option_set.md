---
id: BCSO:0493
label: Intervention option set
module: M17
parent: Information content entity
constraints: A11, A16, A21, A51
predicates: none
links:
  - BCSOR:118 BCSO:0133 | has member: each candidate intervention, annotated with expected benefit, harm, burden and feasibility
  - BCSOR:118 BCSO:0396 | has member: the no-action or deferral option, such as watchful waiting, always kept in the set
  - BCSOR:101 BCSO:0115 | derived from: candidate options are generated from the maintained differential of mechanism hypotheses
  - BCSOR:018 BCSO:0459 | constrained by: the intervention ceiling removes options above the agreed kind or intensity
  - BCSOR:031 BCSO:0109 | has provenance: where each option's estimates came from, and when
---
# BCSO:0493 Intervention option set

## 1. Identity
ID BCSO:0493, label Intervention option set, module M17 Decision, Objective & Value Semantics, release parent Information content entity, tier 2.
Release definition (RC-3.0 draft): "A maintained set of candidate interventions, including no action, each annotated with expected benefit, harm, burden and feasibility for a decision."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a maintained collection of annotated candidates for one decision, analogous to the Differential set BCSO:0115 for hypotheses. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the decision, the candidates (always including no action), and for each one its benefit, harm, burden, feasibility and evidence. In hypotensive shock the set might be fluid bolus, start noradrenaline, transfuse, source control, and no further action with reassessment.
- Differential set BCSO:0115: competing hypotheses. Test: options are actions, hypotheses are explanations; options are derived from hypotheses.
- Care plan BCSO:0193: the chosen, coordinated plan. Test: the option set comes before the choice.
- Pareto front BCSO:0495: the non-dominated subset of options under declared objectives.
- Comparator BCSO:0480: the reference condition in a study; in a decision, no action plays that role.

## 4. Necessary conditions
- A declared decision.
- Two or more candidates, one of which is no action or deferral.
- Annotations of expected benefit, harm, burden and feasibility for each, even when one is UNKNOWN.

## 5. Required attributes
- `decision_ref`, `options[]` each with `intervention_ref`, `expected_benefit`, `expected_harm`, `burden`, `feasibility`, `evidence_refs`, `mechanism_link` (hypothesis it addresses), `status` (active, excluded with reason), `time` (A02), `version`.

## 6. Connections
- is_a Information content entity (release parent).
- has member (BCSOR:118) BCSO:0133 Intervention and BCSO:0396 Watchful waiting.
- derived from (BCSOR:101) BCSO:0115 Differential set.
- constrained by (BCSOR:018) BCSO:0459 Intervention ceiling.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- Incoming: Economic evaluation BCSO:0488 is about it; Shared decision process BCSO:0496 requires it.

## 7. Domain profile bindings
Not warranted: the option set is a decision-support construct with no terminology code, and its members are coded individually in clinical profiles.

## 8. Physiological exemplar
Not a physiological entity. Clinical case: in the three-talk model of shared decision making, "option talk" makes the alternatives explicit, including doing nothing, and compares their benefits and harms [S1, high]. Decision analysis begins by defining the alternatives, including watchful waiting, before estimating probabilities and outcomes [S2, high].

## 9. Failure and pathophysiology
Reasoning failures: omitting no action, so every decision becomes "which treatment"; omitting feasible options outside the clinician's habits; annotations that are stale or have no provenance; options kept that the ceiling or a contraindication excludes [S1, moderate] [authoring judgment].

## 10. Observables and measurement
Number of options considered, presence of the no-action option, completeness of annotations; patient decision aids present options with outcome probabilities in a standard format [S3, high].

## 11. Temporal behaviour
Maintained: options are added as hypotheses change, excluded as contraindications appear, and re-annotated as response data arrive [authoring judgment].

## 12. Clinical reasoning use
Question: what could we do, including nothing, and what does each offer? It prevents premature closure on one treatment and makes the trade-offs discussable. Ignoring it hides the no-action baseline and alternatives the patient might prefer. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Patient decision aids that present options and outcomes improve knowledge and accuracy of risk perception and reduce decisional conflict compared with usual care [Evidence: RCT] [S3, high].

## 14. Non-biological realization
The candidate action set in a planner, including a no-op baseline, each action annotated with expected value, cost and risk [authoring judgment]. Mapping kind: structural; TM1, since planners use the same structure [authoring judgment].

## 15. Mathematical representation
A finite set A = {a_0, a_1, …, a_n} with a_0 = no action, and a map ann: A → (B, H, U, F) of expected benefit, harm, burden and feasibility, each possibly an interval or UNKNOWN. The admissible subset is A_adm = {a ∈ A : feasible, below ceiling, not contraindicated}. The decision chooses from A_adm under a declared rule [S2, high] [authoring judgment].

## 16. Parameters and ranges
- minimum number of options including no action | n_options_min | 2 | count | [authoring judgment]

## 17. Computational realization
An `OptionSet` object versioned with the case. RT08 (planner) generates candidates from mechanism hypotheses and always inserts a no-action option; RT09 (assurance kernel) marks options failing P007 ActionAdmissible as excluded with a reason rather than deleting them; RT05 (semantic validator) refuses a set with no no-action member or with unannotated members. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Intervention option set in its source basis; its members are evaluated one by one by P007 ActionAdmissible and P018 MechanismMatched.

## 19. Executable check
`check_options(s)` refuses a set without a no-action option, refuses members with no benefit or harm annotation (UNKNOWN is allowed, blank is not), and refuses members above the declared intervention ceiling unless marked excluded.

## 20. Falsifier
If decisions made from complete option sets (including no action) were no different from decisions made from a single proposed treatment, in choice or outcome, the class would add no decision value.

## 21. Competency questions
- What are the candidate interventions, including no action?
- What benefit, harm, burden and feasibility does each carry, and on what evidence?
- Which options are excluded, and why?

## 22. Axiom bindings
- A11 Differential preservation: options stay representable until excluded for a stated reason.
- A16 Intervention rationale: each option links to a target and expected response.
- A21 Adverse response monitoring: harms are annotated alongside benefits.
- A51 Decision objective explicitness: options are compared on declared criteria.

## 23. Source register
- S1: Elwyn G, Durand MA, Song J et al., 2017, A three-talk model for shared decision making: multistage consultation process, BMJ 359:j4891.
- S2: Hunink MGM, Weinstein MC, Wittenberg E et al., 2014, Decision Making in Health and Medicine: Integrating Evidence and Values, 2nd edition, Cambridge University Press; page to confirm.
- S3: Stacey D, Légaré F, Lewis K et al., 2017, Decision aids for people facing health treatment or screening decisions, Cochrane Database of Systematic Reviews 4:CD001431.

## 24. Known gaps and limitations
Release finding: the definition names no action as a member, but Intervention BCSO:0133 does not include no action, so the no-action member is linked to Watchful waiting BCSO:0396 (a decision policy). That is the closest class, not an exact one. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
