---
id: BCSO:0496
label: Shared decision process
module: M17
parent: Process
constraints: A12, A25, A51, A52
predicates: none
links:
  - BCSOR:054 BCSO:0447 | performed by: the principal, the affected person whose preferences and goals the decision serves
  - BCSOR:054 BCSO:0172 | performed by: the expert agent (clinician or decision-support system) who brings evidence on options
  - BCSOR:041 BCSO:0445 | requires precondition: the principal has decision-making capacity, or a surrogate or advance directive stands in
  - BCSOR:041 BCSO:0493 | requires precondition: an explicit option set, including no action, for option talk
  - BCSOR:060 BCSO:0184 | recorded in: the decision, options, preferences and rationale are recorded in a decision record
---
# BCSO:0496 Shared decision process

## 1. Identity
ID BCSO:0496, label Shared decision process, module M17 Decision, Objective & Value Semantics, release parent Process (upper level), tier 2.
Release definition (RC-3.0 draft): "A deliberative process in which an expert agent and the affected principal exchange evidence on options and preferences to reach a jointly endorsed decision."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process with two participants in distinct roles and an output (the endorsed decision). Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the principal, the expert agent, the option set, the evidence presented, the preferences elicited, and the endorsed decision. A conversation choosing between surgery and active surveillance for early prostate cancer is one; so is agreeing a time-limited ICU trial with a patient or family.
- Consent BCSO:0444: an authorization of a specified action. Test: consent can follow a decision made without sharing; shared decision making is the deliberation.
- Preference BCSO:0271: an input elicited in the process.
- Human review BCSO:0175: an authorized human checking an inference. Test: review is by an authority, not by the affected principal.
- Paternalistic and purely informed models: one party decides alone. Test: is the decision jointly endorsed?

## 4. Necessary conditions
- An expert agent and the affected principal (or legitimate surrogate).
- Exchange of evidence on options (including no action) and of the principal's preferences.
- A decision both endorse.

## 5. Required attributes
- `principal_ref`, `expert_ref`, `surrogate_ref` if any, `capacity_assessment`, `option_set_ref`, `evidence_presented[]`, `preferences_elicited[]`, `decision`, `endorsement` by each party, `time` (A02), `decision_record_ref`.

## 6. Connections
- is_a Process (release parent, upper level).
- performed by (BCSOR:054) BCSO:0447 Principal and BCSO:0172 Agent.
- requires precondition (BCSOR:041) BCSO:0445 Decision-making capacity and BCSO:0493 Intervention option set.
- recorded in (BCSOR:060) BCSO:0184 Decision record.

## 7. Domain profile bindings
Not warranted: shared decision making has guidelines and measurement instruments but no terminology code that cleanly matches the process in a named profile.

## 8. Physiological exemplar
Not a physiological process. Clinical case: the three-talk model structures the process as team talk (working together, stating that a choice exists), option talk (comparing alternatives) and decision talk (reaching a decision informed by preferences) [S1, high]. NICE recommends embedding shared decision making at all levels of care, with decision aids and approaches such as risk communication in absolute numbers [S3, high].

## 9. Failure and pathophysiology
Failures: options presented without no action or without uncertainty; preferences assumed rather than elicited; a decision recorded as shared that one party made; information overload without support. Each produces decisions misaligned with the principal's values (A52) [S1, moderate] [authoring judgment].

## 10. Observables and measurement
Observer-rated involvement (for example the OPTION scale), patient-reported decisional conflict, and knowledge scores; decision aid trials use these outcomes [S2, high].

## 11. Temporal behaviour
Can be a single encounter or span several; preferences may change, so major decisions are revisited at planned review points [authoring judgment].

## 12. Clinical reasoning use
Question: does the chosen option fit what matters to this person, given the evidence? It is essential for preference-sensitive decisions, where more than one reasonable option exists. Ignoring it produces technically correct choices the principal would not have made. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Decision aids used in shared decisions improve knowledge and risk perception, reduce decisional conflict and increase patients' active role, compared with usual care [Evidence: RCT] [S2, high].

## 14. Non-biological realization
A human-AI collaborative decision protocol in which the system presents options with uncertainty, elicits the user's preferences and records a jointly endorsed choice [authoring judgment]. Mapping kind: functional; TM0.

## 15. Mathematical representation
Expert supplies the option set A and outcome model P(o | a); the principal supplies utility U_p(o) (elicited, possibly partial). The shared decision chooses a* = argmax_a Σ_o P(o|a) U_p(o) when U_p is elicitable; otherwise a* is the option endorsed after deliberation, with endorsement flags e_expert = e_principal = 1 [authoring judgment].

## 16. Parameters and ranges
Not warranted: the process has no numeric parameters that a case test could read; its quality is assessed by instruments whose scores belong to the measurement profile.

## 17. Computational realization
A `SharedDecision` process record producing a decision record. RT09 (assurance kernel) checks that capacity was assessed or a surrogate or directive applies before a preference-sensitive action proceeds; RT05 (semantic validator) refuses a decision marked shared without an option set that includes no action, elicited preferences and endorsement by both parties; RT12 (provenance and replay) keeps the record. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Shared decision process in its source basis; it supplies the authority and preference inputs that P007 ActionAdmissible reads through Consent and Authority.

## 19. Executable check
`check_sdm(s)` refuses a shared decision with no principal or surrogate, no capacity assessment, no option set including no action, or no endorsement by the principal.

## 20. Falsifier
If principals who went through the recorded process reported that the decision did not reflect their preferences and that they had not endorsed it, the process was not shared as recorded.

## 21. Competency questions
- Which options, including no action, were discussed with what evidence?
- What did the principal prefer, and does the decision reflect it?
- Did the principal have capacity, or who decided on their behalf?

## 22. Axiom bindings
- A12 Uncertainty explicitness: evidence on options is shared with its uncertainty.
- A25 Authority before mutation: a preference-sensitive action needs the principal's or surrogate's authorization.
- A51 Decision objective explicitness: the goals guiding the decision are stated.
- A52 Value plurality: the principal's values are elicited rather than assumed.

## 23. Source register
- S1: Elwyn G, Durand MA, Song J et al., 2017, A three-talk model for shared decision making: multistage consultation process, BMJ 359:j4891.
- S2: Stacey D, Légaré F, Lewis K et al., 2017, Decision aids for people facing health treatment or screening decisions, Cochrane Database of Systematic Reviews 4:CD001431.
- S3: National Institute for Health and Care Excellence, 2021, Shared decision making, guideline NG197.

## 24. Known gaps and limitations
Release finding: the definition names "the affected principal" but surrogate decision making (family for an incapacitated ICU patient) is the commonest critical-care case; the class should say "or legitimate surrogate". No relation runs from the process to Consent BCSO:0444 as its product ("produces" is wished for). Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
