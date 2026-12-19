---
id: BCSO:0337
label: Rebound effect
module: M05
parent: BCSO:0014
constraints: A07, A20, A36, A45
predicates: none
links:
  - BCSOR:026 BCSO:0340 | mediated by: counter-adaptive target up-regulation during exposure is what produces the overshoot on removal
  - BCSOR:105 BCSO:0415 | triggered by: abrupt de-escalation or discontinuation of the agent starts it
  - BCSOR:028 BCSO:0155 | manifests as: clinically it appears as deterioration shortly after a dose reduction or stop
  - BCSOR:024 BCSO:0088 | causes: under the mechanistic model, withdrawal overshoot can precipitate an acute failure such as myocardial infarction
  - BCSOR:066 BCSO:0213 | has boundary condition: it applies only to variables under adapted regulation and only within a window after withdrawal
  - BCSOR:025 BCSO:0409 | contributes to: the overshoot is the reason a titration rule for these agents specifies a taper
---
# BCSO:0337 Rebound effect

## 1. Identity
ID BCSO:0337, label Rebound effect, module M05 Stress, Adaptation & Compensation, release parent BCSO:0014 Process, tier 2.
Release definition (RC-3.0 draft): "A transient overshoot of a regulated variable beyond baseline after abrupt withdrawal of an agent to which the system has adapted."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process: a time-bounded excursion of a regulated variable, consistent with the parent Process BCSO:0014. The disposition that makes it possible is Physical dependence BCSO:0335; this class is its realization, which is why the two records point at each other from opposite directions. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the exposure history, the regulated variable, the baseline against which overshoot is judged, the peak excursion, the latency from withdrawal and the duration. Instances: tachycardia, hypertension and angina after abrupt beta-blocker cessation; rebound acid hypersecretion after stopping a proton pump inhibitor; rebound insomnia after a short-acting hypnotic; rebound nasal congestion after topical decongestants.
- Withdrawal syndrome: the whole clinical picture on removal, which may include features not explicable as overshoot of one variable. This class is the overshoot of a regulated variable specifically, which is narrower and measurable.
- Physical dependence BCSO:0335: the disposition; this process realizes it.
- Recurrence BCSO:0162 and Relapse BCSO:0168: return of the original condition. The separating tests are the time course, which follows the agent's elimination rather than the disease's natural history, and the magnitude, since rebound goes beyond baseline rather than back to it (A45 makes that baseline explicit).
- Exogenous feedback suppression BCSO:0332: produces an undershoot, a deficient axis, not an overshoot; the two are opposite in direction and should not share a record.
- Sensitization BCSO:0330: increased responsiveness, which can be the mechanism, while the rebound is the resulting excursion.
- Deterioration BCSO:0155: the generic worsening; rebound is the specific post-withdrawal, self-limited form.

## 4. Necessary conditions
- Prior adaptation to the agent, demonstrated or inferred from exposure.
- Withdrawal or substantial reduction of the agent.
- An excursion of the regulated variable beyond the pre-treatment baseline, not merely back to it: the overshoot is the definitional content.
- Transience, with a declared window; a sustained change past the window is a new state and not this class.

## 5. Required attributes
- `agent_ref`, `exposure_history`, `regulated_variable` with unit, `pretreatment_baseline`, `peak_value` and time to peak, `duration`, `withdrawal_mode` (abrupt or tapered), `mechanism` where known, `population_context` (A45), `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- mediated by (BCSOR:026) BCSO:0340 Target up-regulation: the counter-adaptation built during exposure is unopposed once the agent is gone.
- triggered by (BCSOR:105) BCSO:0415 De-escalation: an abrupt reduction or stop initiates it; a taper is the same act performed so as to avoid it.
- manifests as (BCSOR:028) BCSO:0155 Deterioration: at the bedside the first appearance is a worsening shortly after a change in therapy.
- causes (BCSOR:024) BCSO:0088 Acute failure: asserted under the mechanistic model in field 8 (A14), for example withdrawal-associated myocardial infarction.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: it holds only for variables under adapted regulation, inside a window set by the agent's kinetics.
- contributes to (BCSOR:025) BCSO:0409 Titration rule: the taper exists because of this process.
- Incoming: Physical dependence BCSO:0335 is realized in it; Target up-regulation BCSO:0340 causes it.

## 7. Domain profile bindings
A clinical profile can bind the consequence rather than the process: beta-blocker withdrawal is recorded as a medication event plus the resulting finding (tachycardia, angina), and SNOMED CT carries drug withdrawal concepts [S1, moderate]. There is no code for "overshoot beyond baseline", so the baseline comparison has to be carried by the record, which is a reason this class exists.

## 8. Physiological exemplar
Beta-blockade: chronic beta-adrenergic antagonism raises beta-receptor density, shown in human lymphocytes after propranolol administration [S2, moderate]. On abrupt cessation, circulating catecholamines act on an up-regulated receptor population, giving tachycardia, rise in blood pressure, increased myocardial oxygen demand and, in patients with coronary disease, angina, arrhythmia or infarction; the metoprolol label states that abrupt cessation in patients with ischaemic heart disease has been followed by exacerbation of angina and, in some cases, myocardial infarction, and directs gradual reduction over one to two weeks with observation [S3, high] (label section to confirm). The excursion appears within about 24 to 72 hours of the last dose for short-acting agents and settles over days to about two weeks as receptor density returns [S4, moderate]. The proton pump inhibitor case is the cleanest demonstration outside cardiology: in healthy volunteers, 8 weeks of esomeprazole followed by withdrawal produced acid-related symptoms above baseline in previously asymptomatic people, so the rebound is attributable to the drug and not to a returning disease [S5, high].

## 9. Failure and pathophysiology
The characteristic failure is misattribution: the post-withdrawal excursion is read as the original disease returning, the agent is restarted at full dose, and the dependence is confirmed rather than resolved; this is the mechanism by which proton pump inhibitors and hypnotics become indefinite [S5, high]. The second failure is a stop at a transition of care with no record of the exposure, so the rebound presents to a different team as a new illness. The third is the mirror error, ascribing a genuine relapse to rebound and withholding treatment past the window.

## 10. Observables and measurement
The regulated variable itself, against a pre-treatment baseline for the same system: heart rate and blood pressure after beta-blocker withdrawal, gastric acid output or symptom scores after proton pump inhibitor withdrawal, sleep latency after hypnotic withdrawal. The measurement discipline is the baseline, since without a pre-treatment value an overshoot cannot be distinguished from a return (A45), and the timing, since the window is set by elimination kinetics (A44). [authoring judgment]

## 11. Temporal behaviour
Latency of a few elimination half-lives, peak within hours to days, resolution over days to weeks as the counter-adaptation reverses; for beta-blockade, receptor density returns over days to about two weeks [S4, moderate]. The asymmetry matters: the adaptation was built over weeks and reverses over days, so the system passes through a period of mismatch, which is exactly where the risk sits (A36).

## 12. Clinical reasoning use
Question: is this deterioration the disease returning or the withdrawal of the treatment? The error from ignoring the class is restarting an agent that was not needed, or stopping an agent abruptly in a patient with coronary disease; the error from over-applying it is waiting out a true relapse while calling it rebound [S3, high] [S5, high].

## 13. Intervention and pharmacological evidence
Prevention is tapering: beta-blocker labels direct gradual reduction over one to two weeks with observation, and restarting if symptoms recur [Evidence: guideline] [S3, high] (label section to confirm). Stepwise withdrawal with on-demand dosing reduces rebound symptoms after proton pump inhibitor therapy, and the demonstration that rebound occurs in healthy volunteers is the basis for deprescribing guidance [Evidence: RCT] [S5, high]. For beta-blocker withdrawal already under way, reinstating the beta-blocker and avoiding unopposed alpha stimulation is the management, and perioperative continuation rather than withdrawal is advised in patients on chronic therapy [Evidence: guideline] [S6, moderate].

## 14. Non-biological realization
Overshoot when a long-applied guardrail or steering input is removed after the base system compensated for it: a rate limiter removed after upstream services grew to assume it, a control loop whose integral term has wound up against a constraint, an autoscaler released from a manual floor. In all of them the magnitude of the overshoot is a measure of how much adaptation the override had accumulated. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Take a regulated variable y with an adapted drive u. During exposure, the agent contributes -a and the system adapts its drive to u* with f(u*, -a) = y_baseline. The adaptation obeys du/dt = -(u - u_unadapted)/tau_adapt once the agent is removed, and the agent's effect decays with the elimination time constant tau_elim. The excursion is y(t) = f(u(t), -a * e^(-t/tau_elim)), with peak overshoot approximately proportional to (u* - u_unadapted) when tau_elim is much smaller than tau_adapt, and approaching zero when the agent is withdrawn slowly enough that tau_effective is comparable to tau_adapt. That is the formal content of tapering: make the effective removal time constant of the same order as the adaptation time constant, and the overshoot term vanishes.

## 16. Parameters and ranges
- latency of beta-blocker withdrawal features after the last dose | T_lat_BB | about 24 to 72 | h | [S4, moderate]
- advised beta-blocker withdrawal period | T_taper_BB | about 7 to 14 | d | [S3, high]
- duration of proton pump inhibitor treatment sufficient to produce rebound acid hypersecretion in healthy volunteers | T_PPI | 8 | weeks | [S5, high]
- duration of acid rebound symptoms after proton pump inhibitor withdrawal | T_rebound_PPI | up to about 4 | weeks | [S5, high]
- condition under which overshoot is large | cond_overshoot | elimination time constant much shorter than adaptation time constant | dimensionless | [authoring judgment]

## 17. Computational realization
A `ReboundEvent` record `{agent, exposure_history, variable, baseline, peak, latency, duration, withdrawal_mode}` plus a prospective `rebound_risk` flag computed from the exposure history at the moment a stop is ordered. RT05 (semantic validator) refuses to classify a post-stop deterioration as disease recurrence when the latency fits the agent's kinetics and no pre-treatment baseline is on record; RT07 (reasoning engine) keeps rebound in the differential for any deterioration within the window; RT08 proposes the taper schedule as the admissible form of the stop. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It is a trigger for P017 ReassessmentRequired, since a response in the wrong direction after a treatment change is exactly the pattern that predicate names, and it bears on P011 Recurrence, whose criteria must exclude an overshoot attributable to withdrawal before a recurrence is declared. [authoring judgment]

## 19. Executable check
`classify_post_withdrawal(event)` returns rebound, recurrence or UNKNOWN. It refuses rebound without a pre-treatment baseline for the variable, refuses rebound when the excursion stayed at or below baseline, which is a return rather than an overshoot, and refuses rebound when the latency is inconsistent with the agent's elimination kinetics. It returns UNKNOWN rather than recurrence when the exposure history is incomplete.

## 20. Falsifier
If, after abrupt withdrawal of an agent to which the system was adapted, the regulated variable returned to the pre-treatment baseline without exceeding it, on adequate sampling, there was no rebound for that variable. If an excursion beyond baseline persisted well past the window and past the reversal of the counter-adaptation, it is a new state and the classification is wrong.

## 21. Competency questions
- Is this deterioration rebound or the original condition returning, and what distinguishes them here?
- What taper makes the overshoot acceptably small for this agent and this patient?
- What was the pre-treatment baseline for the variable now being measured?

## 22. Axiom bindings
- A07 Compensation distinction: the pre-withdrawal stability was the agent holding an adapted system, not an absence of adaptation.
- A20 Nonresponse reassessment: a worsening after a treatment change is a response in the wrong direction and obliges reassessment rather than a simple restart.
- A36 Reversibility awareness: adaptation and its reversal have different time constants, which is why the overshoot exists at all.
- A45 Reference contextuality: the overshoot is defined against a declared pre-treatment baseline for the same system.

## 23. Source register
- S1: SNOMED International, SNOMED CT, drug withdrawal and drug withdrawal syndrome concepts; release and concept identifiers to confirm.
- S2: Aarons RD, Nies AS, Gal J, Hegstrand LR and Molinoff PB, 1980, Elevation of beta-adrenergic receptor density in human lymphocytes after propranolol administration, Journal of Clinical Investigation 65(5):949 to 957.
- S3: Metoprolol tartrate product labelling, as published on DailyMed (US National Library of Medicine); warning on ischaemic heart disease and abrupt cessation, with advice to reduce gradually over one to two weeks; label version and section to confirm.
- S4: Brunton LL, Hilal-Dandan R and Knollmann BC (editors), 2017, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; adrenergic antagonists and withdrawal phenomena; edition and page to confirm.
- S5: Reimer C, Sondergaard B, Hilsted L and Bytzer P, 2009, Proton-pump inhibitor therapy induces acid-related symptoms in healthy volunteers after withdrawal of therapy, Gastroenterology 137(1):80 to 87.
- S6: Fleisher LA, Fleischmann KE, Auerbach AD et al., 2014, ACC/AHA guideline on perioperative cardiovascular evaluation and management of patients undergoing noncardiac surgery, Journal of the American College of Cardiology 64(22):e77 to e137; continuation of beta-blockers in patients on chronic therapy.

## 24. Known gaps and limitations
Release finding: the definition requires "abrupt" withdrawal, which makes a slow-taper overshoot formally outside the class even though it is the same process at lower amplitude; the record treats withdrawal mode as a required attribute instead, and a reviewer should consider dropping "abrupt" from the definition. The definition also says "transient" without a horizon, so the boundary with a new state is left to the record. The parent Process BCSO:0014 is correct but generic: the class is specifically a regulated-variable excursion, and a sibling under Transition BCSO:0023 or a link to Trajectory BCSO:0022 might carry more. Wanted relation: an "overshoots" relation from a process to a variable and a baseline; BCSOR:028 manifests as and BCSOR:066 has boundary condition are used instead and carry less.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
