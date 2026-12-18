---
id: BCSO:0400
label: Adherence
module: M09
parent: Quality
constraints: A02, A03, A12, A20
predicates: P017
links:
  - BCSOR:117 BCSO:0172 | quality of: adherence inheres in the agent who carries out the regimen (patient, carer or clinician)
  - BCSOR:008 BCSO:0402 | has target: adherence is read against the agreed dosing regimen as its reference trajectory
  - BCSOR:109 BCSO:0229 | has phase: initiation, implementation and persistence are the three phases adherence is assessed in
  - BCSOR:010 BCSO:0236 | sensed by: adherence is known only through an observation act (pill count, refill record, electronic cap, drug level, direct observation)
  - BCSOR:025 BCSO:0579 | contributes to: adherence is one contributor to the exposure the system actually receives
---
# BCSO:0400 Adherence

## 1. Identity
ID BCSO:0400, label Adherence, module M09 Intervention & Treatment Logic, release parent Quality (upper level).
Release definition (RC-3.0 draft, Tier 1): "The extent to which an agent's behavior corresponds to an agreed recommendation or regimen, across initiation, implementation and persistence."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of an agent's behaviour over an interval, graded by its correspondence to an agreed regimen. Parent Quality fits: adherence inheres in the agent and is not itself the behaviour or the regimen. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the agreed regimen, the phase (initiation, implementation, persistence) and the interval: a patient who collected a metoprolol prescription (initiated), took 70 percent of prescribed doses over 30 days (implementation), and stopped at day 40 (non-persistence).
- Intervention fidelity BCSO:0405: whether a delivered intervention matched its specification, usually judged on the provider or the delivery system. Adherence is the behaviour of the agent the regimen was agreed with. Test: who carried out the act? A nurse missing a noradrenaline bag change is a fidelity problem; a patient skipping tablets at home is adherence.
- Implementation failure BCSO:0437: the process of failing to deliver as specified. Low adherence is one cause of it in self-administered regimens.
- Dosing regimen BCSO:0402: the specification adherence is measured against.
- Exposure BCSO:0579: what the system actually receives; adherence contributes to it, together with absorption and clearance.
- Nonresponse BCSO:0150: is declared only after adequate exposure; unknown adherence blocks the declaration.

## 4. Necessary conditions
- An agreed recommendation or regimen exists. Without one there is no reference to correspond to.
- An agent who is expected to act on it.
- An observation of the agent's behaviour over a declared interval. Adherence is never assumed from the prescription alone (A03).

## 5. Required attributes
- `agent_ref`, `regimen_ref`, `phase` (initiation, implementation, persistence or discontinuation), `measure` (proportion of doses taken, proportion of days covered, timing adherence), `method` of observation, `interval` (A02), `value` with unit (fraction or percent), `uncertainty`.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0172 Agent: the patient taking an oral beta-blocker, or the carer administering it.
- has target (BCSOR:008) BCSO:0402 Dosing regimen: the regimen is the reference; "has target" is the nearest relation for "measured against" (field 24).
- has phase (BCSOR:109) BCSO:0229 Phase: initiation, implementation, persistence in the ABC taxonomy.
- sensed by (BCSOR:010) BCSO:0236 Observation act: refill records, electronic monitoring caps, drug levels, directly observed therapy.
- contributes to (BCSOR:025) BCSO:0579 Exposure: missed doses lower exposure; adherence is a partial cause, not the only one.
- Incoming: Failure attribution BCSO:0436 names non-adherence as one of the causes it can assign.

## 7. Domain profile bindings
Not warranted: adherence measures (proportion of days covered, medication possession ratio) are methods bound in a pharmacy or research profile, not a single external code for this class.

## 8. Physiological exemplar
A patient on chronic oral metoprolol who misses doses for several days loses beta-1 blockade; heart rate and blood pressure rise, and abrupt cessation of a beta-blocker carries a recognised rebound risk (tachycardia, angina) [S3, moderate]. In the shock setting the reverse question matters: whether the patient took the beta-blocker that morning determines whether a blunted heart rate response to haemorrhage is drug effect or something else [authoring judgment].

## 9. Failure and pathophysiology
WHO estimated that adherence to long-term therapy in developed countries averages about 50 percent [S1, moderate]. The reasoning failure is reading non-adherence as nonresponse and escalating or switching therapy; uncontrolled blood pressure despite prescribed drugs is often pseudo-resistance from non-adherence or measurement artefact [S4, high]. The opposite failure is assuming adherence from an active prescription (A03, A12).

## 10. Observables and measurement
No method is a gold standard. Self-report and pill counts overestimate; pharmacy refill data give proportion of days covered over long intervals; electronic monitoring caps give timing of each opening; drug or metabolite levels confirm recent intake but not pattern [S2, high]. Each method observes a different phase: refill data see persistence, electronic monitoring sees implementation [S2, high].

## 11. Temporal behaviour
Adherence has three phases: initiation (first dose taken), implementation (the extent to which actual dosing matches the regimen from initiation to last dose), and discontinuation, with persistence the time between initiation and discontinuation [S2, high]. Implementation typically declines over months; a single number without its interval and phase is ambiguous [authoring judgment].

## 12. Clinical reasoning use
Question: did the agent actually follow the regimen, in which phase did it break down, and is exposure therefore adequate to interpret the response? Ignoring the class produces escalation for pseudo-resistance and false nonresponse [S4, high].

## 13. Intervention and pharmacological evidence
Confirming adherence and correcting measurement technique before declaring resistant hypertension is recommended [Evidence: guideline] [S4, high]. Interventions to raise adherence (simplified once-daily regimens, reminders, directly observed therapy) have variable and often modest effects [Evidence: expert consensus] [S1, moderate].

## 14. Non-biological realization
Execution adherence of an agent to an agreed operating policy: a field technician who acknowledged a maintenance schedule and performed 70 percent of scheduled checks on time over a quarter. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For a regimen with prescribed dose times {τ_1, ..., τ_n} on interval [t_0, t_1] and observed intake times {s_j}: initiation I = [first s_j exists]; implementation A_impl = |{i : ∃ s_j with |s_j − τ_i| ≤ δ}| / n for timing tolerance δ; persistence P = t_disc − t_init. Proportion of days covered PDC = days with supply / days in interval [S2, high]. Every value carries its method and uncertainty. [authoring judgment]

## 16. Parameters and ranges
- average adherence to long-term therapy, developed countries | A_LT | about 50 | percent | [S1, moderate]
- common research threshold for "adherent" by proportion of days covered | PDC_min | 80 | percent | [authoring judgment]

## 17. Computational realization
An `Adherence` quality value attached to an agent and a regimen, with phase, method, interval and value. RT06 (event-sourced state store) holds the observations it is derived from; RT05 (semantic validator) refuses an adherence value with no method or interval and refuses "adherent" inferred from an order alone (A03); RT07 (differential and inference engine) reads it as an input to Failure attribution BCSO:0436 before nonresponse is accepted. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): non-adherence is a form of implementation failure for self-administered regimens, one of the listed triggers; adherence UNKNOWN keeps a candidate nonresponse from being read as mechanism failure [S5, high]. P017 does not name this class in its source basis; binding is by authoring judgment.

## 19. Executable check
`adherence(agent, regimen, interval, method)` returns a value with uncertainty. It refuses a value with no regimen, no method or no interval; refuses to return "adherent" from the existence of an order or prescription; and returns UNKNOWN, not adherent, when no observation exists (A12).

## 20. Falsifier
If measured adherence (by a validated method, in a given phase) did not predict exposure or response in a regimen where the drug has an established exposure-response relation, the class as specified would add nothing to interpretation of that response.

## 21. Competency questions
- Did the agent start, carry out and persist with the agreed regimen, and how do we know?
- Is apparent nonresponse explained by non-adherence?
- Which phase of adherence failed, so that the right remedy is chosen?

## 22. Axiom bindings
- A02 State-time binding: adherence is defined over an interval and phase.
- A03 Observation-state separation: a prescription or a self-report is an observation, not the behaviour.
- A12 Uncertainty explicitness: unknown adherence is not collapsed into adherent.
- A20 Nonresponse reassessment: adequate exposure is required before nonresponse; adherence is part of adequacy.

## 23. Source register
- S1: World Health Organization, 2003, Adherence to Long-Term Therapies: Evidence for Action, Geneva: WHO; page to confirm.
- S2: Vrijens B, De Geest S, Hughes DA et al., 2012, A new taxonomy for describing and defining adherence to medications, British Journal of Clinical Pharmacology 73(5):691 to 705.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapter on adrenergic antagonists; edition and page to confirm.
- S4: Calhoun DA, Jones D, Textor S et al., 2008, Resistant hypertension: diagnosis, evaluation, and treatment. A scientific statement from the American Heart Association Professional Education Committee, Hypertension 51(6):1403 to 1419 (also Circulation 117(25):e510 to e526).
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P017.

## 24. Known gaps and limitations
Release finding: no relation expresses "measured against a reference specification"; BCSOR:008 has target is used for the regimen, and the same gap affects Intervention fidelity BCSO:0405. A relation such as "assessed against / reference for assessment of" would help. The definition says "agreed", so a regimen imposed without agreement (involuntary treatment) falls outside the class; a profile must say whether that is intended. The why_needed cites WHO 2003 and the ABC taxonomy, which this record uses; the ABC taxonomy calls the third phase "discontinuation" and treats persistence as a duration, which the definition's "persistence" approximates. Wanted link: Behavioral intervention BCSO:0412 (Tier 2) is the natural class for adherence-raising interventions (wanted link, from BCSO:0412: BCSOR:039 targets BCSO:0400).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
