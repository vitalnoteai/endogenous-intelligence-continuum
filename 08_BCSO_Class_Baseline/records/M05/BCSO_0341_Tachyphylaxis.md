---
id: BCSO:0341
label: Tachyphylaxis
module: M05
parent: BCSO:0328
constraints: A07, A12, A20, A45
predicates: none
links:
  - BCSOR:111 BCSO:0147 | inhibits: the response expected from the next dose is not obtained, and raising the dose often does not restore it
  - BCSOR:019 BCSO:0579 | perturbed by: it is driven by closely spaced repeated or continuous exposure rather than by cumulative exposure alone
  - BCSOR:024 BCSO:0150 | causes: it is one mechanism of nonresponse to a continued intervention, asserted under the mechanisms named in field 8
  - BCSOR:027 BCSO:0557 | moderated by: receptor reserve determines how much loss of coupling the response can absorb before it falls
  - BCSOR:023 BCSO:0047 | depletes: for indirectly acting sympathomimetics, the releasable transmitter pool is consumed faster than it is refilled
  - BCSOR:071 BCSO:0227 | has latency: minutes to hours after the first doses, which is the separating test against slower desensitization
---
# BCSO:0341 Tachyphylaxis

## 1. Identity
ID BCSO:0341, label Tachyphylaxis, module M05 Stress, Adaptation & Compensation, release parent BCSO:0328 Desensitization, tier 3.
Release definition (RC-3.0 draft): "Desensitization that develops within minutes to hours over a few doses and is often not overcome by increasing dose."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, like its parent Desensitization BCSO:0328: a time course of falling responsiveness, distinguished from it by rate and by the dose-independence of the loss, not by a different ontological kind. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the dosing pattern, the response at each dose at matched input, the time to loss, and whether the loss was overcome by escalation. Three mechanistically distinct families carry this label.
- Depletion tachyphylaxis: ephedrine and other indirectly acting sympathomimetics act by displacing noradrenaline from vesicular stores, and repeated boluses exhaust the releasable pool within a few doses, so the next dose has less to release [S2, high]. Escalation does not help, because the deficit is substrate rather than sensitivity, which is the clearest case of the definition's "not overcome by increasing dose".
- Nitrate tachyphylaxis: continuous nitroglycerin exposure produces loss of vasodilator response over hours, with impaired bioactivation through mitochondrial aldehyde dehydrogenase and increased vascular superoxide among the proposed mechanisms; it is prevented by a nitrate-free interval rather than by escalation [S3, high].
- Receptor-level tachyphylaxis: rapid uncoupling and internalization at the agonist-occupied receptor, which is the parent class's mechanism operating at its fastest [S4, high].
Distinctions by ID:
- Desensitization BCSO:0328: the parent. The separating test is rate: minutes to hours over a few doses here, against minutes to days there, and escalation that typically restores some response in slower desensitization but not here.
- Tolerance BCSO:0076: the system-level need for more intensity for the same effect, developing over days to weeks and partly pharmacokinetic. Tachyphylaxis is fast and is defined at matched input.
- Target down-regulation BCSO:0339: loss of receptor number, which takes hours to days and is too slow to account for a loss within minutes.
- Intervention resistance BCSO:0329: persistent or heritable non-response; tachyphylaxis recovers after a pause, which is the test.
- Rebound effect BCSO:0337: an overshoot on withdrawal, a different phenomenon that can follow the same exposure.
- Clinical "catecholamine tachyphylaxis" in prolonged shock is a system-level, multifactorial phenomenon and only partly this class: see field 24.

## 4. Necessary conditions
- Repeated or continuous exposure with short intervals between doses.
- A measured fall in response at matched input within minutes to hours and within a few doses (remove the rate condition and this is ordinary desensitization).
- Dose escalation that does not restore the original response, or restores it only transiently; this is the definition's distinguishing clinical feature.
- Recovery of responsiveness after a pause in exposure, which separates it from resistance.

## 5. Required attributes
- `agent_ref`, `dosing_pattern` (bolus count and interval, or infusion rate and duration), `response_per_dose[]` at matched input, `time_to_loss`, `escalation_attempted` and its result, `recovery_interval` and recovered response, `proposed_mechanism` (depletion, impaired bioactivation, receptor uncoupling), `population_context` (A45), `time` (A02).

## 6. Connections
- is_a BCSO:0328 Desensitization (release parent, M05).
- inhibits (BCSOR:111) BCSO:0147 Expected response: the predicted effect of the next dose is not obtained.
- perturbed by (BCSOR:019) BCSO:0579 Exposure: closely spaced exposure is the driver, and the spacing matters as much as the amount.
- causes (BCSOR:024) BCSO:0150 Nonresponse: asserted under the mechanisms named in field 8 (A14).
- moderated by (BCSOR:027) BCSO:0557 Receptor reserve: a system with spare receptors tolerates a loss of coupling before its response falls, so the same loss produces tachyphylaxis in one tissue and not in another.
- depletes (BCSOR:023) BCSO:0047 Resource pool: for indirect sympathomimetics the releasable vesicular transmitter pool is the resource that runs out.
- has latency (BCSOR:071) BCSO:0227 Latency: minutes to hours, which is the operational test against the slower forms.
- Incoming: Desensitization BCSO:0328 names catecholamine tachyphylaxis as a phenomenon read through it; Dose adjustment BCSO:0401 and Titration rule BCSO:0409 in M09 are the decisions this class is meant to block, since escalation is the wrong response to it.

## 7. Domain profile bindings
Not warranted: tachyphylaxis has clinical currency but no code that matches the class, and its proposed mechanisms are cell-biological rather than clinical concepts; a profile records the agent, the dosing pattern and the response series instead.

## 8. Physiological exemplar
Ephedrine in the operating theatre. Ephedrine raises blood pressure largely by displacing noradrenaline from sympathetic nerve terminals; after a few repeated boluses the releasable pool is depleted and successive doses produce progressively smaller pressor responses, a textbook tachyphylaxis that escalation does not reverse and that resolves only as stores are replenished [S2, high]. The clinical consequence is specific: the correct next step is a directly acting agent such as phenylephrine or noradrenaline, not more ephedrine. Nitroglycerin is the second canonical case: continuous intravenous or transdermal exposure produces loss of haemodynamic and anti-ischaemic effect, with impaired bioactivation and increased vascular oxidative stress among the mechanisms, and the established countermeasure is a nitrate-free interval of about 8 to 12 hours rather than a higher dose [S3, high] [S5, moderate]. In the haemorrhage and shock exemplar the class is what separates two bedside situations that look alike: an ephedrine or nitrate response that fades within minutes to hours at matched input, which is tachyphylaxis, and a noradrenaline requirement that climbs over many hours in prolonged shock, which is multifactorial vasoplegia and not primarily this class [S6, moderate].

## 9. Failure and pathophysiology
The reasoning failure is escalation. The definition's own clause, that the loss is often not overcome by increasing dose, means that the most natural bedside response is the wrong one, and escalation then adds exposure-related harm to an ineffective dose: for nitrates, more drug on a tolerant vasculature; for ephedrine, more displacement of a pool that is already empty [S2, high] [S3, high]. The second failure is attribution: a fading response is read as worsening disease, so the differential is not reopened although A20 requires it. The third is the mirror error of excusing genuine deterioration as tachyphylaxis. The separating evidence is the response to a pause and to a mechanistically different agent, and both are cheap to obtain [authoring judgment].

## 10. Observables and measurement
A series of responses at matched input: for ephedrine, the increment in mean arterial pressure per identical bolus; for nitrates, the fall in blood pressure or the exercise time to angina at a constant dose over the first day of continuous therapy; experimentally, a fall in E_max with little change in EC50 where the mechanism is depletion, and a right shift where coupling is lost with receptor reserve intact [S2, high] [S3, high] [S4, high]. The input must be verified: a falling response with a falling infusion rate or plasma concentration is a pharmacokinetic change, not tachyphylaxis.

## 11. Temporal behaviour
Onset within minutes to a few hours and within a few doses, which is the class's defining feature; recovery over an interval of hours, which for nitrates is the basis of intermittent dosing with a nitrate-free period and for depletion tachyphylaxis is the time needed to refill transmitter stores [S2, high] [S3, high] [S5, moderate]. The slower forms of the parent class, receptor internalization over tens of minutes and down-regulation over hours to days, lie outside this window [S4, high].

## 12. Clinical reasoning use
Question: has this agent stopped working because the target or its substrate is exhausted, in which case the dose should not be raised and the agent should be changed or paused, or because the disease has advanced or the exposure has fallen? The error from ignoring the class is a dose spiral on a drug that cannot work faster than its mechanism allows; the release row's why_needed, that the class distinguishes rapid from slow loss of response, holds, and the practical content is the escalation prohibition [S1, high].

## 13. Intervention and pharmacological evidence
For indirectly acting sympathomimetics, switching to a directly acting agent rather than repeating the dose is the standard response to tachyphylaxis [Evidence: mechanistic] [S2, high]. For nitrates, an intermittent dosing schedule with a nitrate-free interval of about 8 to 12 hours prevents or limits tolerance, and this is reflected in chronic nitrate labelling and in stable angina guidance [Evidence: guideline] [S5, moderate] [S3, high]. In septic shock with high noradrenaline requirements, adding vasopressin acts through a different receptor system and is suggested by guidelines as a dose-sparing strategy, while corticosteroids restore vascular catecholamine responsiveness and shorten time to shock reversal [Evidence: guideline] [S7, high]. The mechanisms of nitrate tolerance, including impaired bioactivation and increased superoxide production, are supported by experimental work rather than by outcome trials [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
Rapid fatigue of a repeated prompt or steering effect, as the release row's translation note puts it: an instruction, nudge or alert that works on its first presentation and loses effect within a few repetitions, where repeating it more loudly does not restore the effect and a pause or a different channel does [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Two mechanism-specific forms. Depletion: with releasable pool P, release per dose proportional to P, and refilling at rate k_r toward P_0, dP/dt = k_r(P_0 − P) − Σ_j α·P·δ(t − t_j); the response to the j-th of n closely spaced identical boluses falls geometrically, R_j ∝ P_0(1 − α)^(j−1) when the interval is short relative to 1/k_r, which makes escalation ineffective because the response is limited by P, not by dose [authoring judgment]. Coupling loss: the parent class's form, E(C, t) = E_max·φ(t)·C^n/(EC50^n + C^n) with φ(t) = φ_inf + (1 − φ_inf)e^(−t/τ_d), where tachyphylaxis is the case of τ_d in the range of minutes to a few hours and φ_inf low enough that raising C cannot recover E, which happens once receptor reserve is exhausted [S4, high]. The practical discriminator is that in the depletion form the loss is insensitive to C, while in the coupling form a higher C recovers part of the response until reserve is gone.

## 16. Parameters and ranges
- time window within which the loss develops, defining the class | t_tachy | minutes to hours | h | [S1, high]
- number of doses over which the loss appears | n_doses | a few, typically 2 to 5 for ephedrine boluses | count | [S2, high]
- nitrate-free interval used to prevent nitrate tolerance | t_nitrate_free | 8 to 12 | h | [S5, moderate]
- time to measurable loss of nitroglycerin haemodynamic effect during continuous exposure | t_NTG_tol | within about 24 | h | [S3, high]
- residual response fraction at maintained exposure | phi_inf | k_r/(k_r + k_d(A)) | dimensionless | [S4, high]
- mean arterial pressure target in septic shock, against which pressor response is judged | MAP_target | 65 | mmHg | [S7, high]

## 17. Computational realization
A `Tachyphylaxis` assertion over a dosing series: agent, dose times and amounts, response per dose at matched input, escalation result, pause result, proposed mechanism. RT05 (semantic validator) computes the response per identical dose and flags a monotone fall within the class's time window; RT07 raises the A20 reassessment obligation and, unlike for slow desensitization, marks dose escalation as unsupported for this mechanism; RT08 (planner) proposes a mechanistically different agent or a timed pause rather than an increase, with the choice recorded against P018 MechanismMatched; RT04 refuses a response series whose input was not matched. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class; like its parent it is a trigger of P017 ReassessmentRequired through the nonresponse term rather than a predicate input of its own.

## 19. Executable check
`tachyphylaxis(agent, series)` returns TRUE, FALSE or UNKNOWN. It refuses TRUE when the input was not held constant or verified, refuses TRUE when the loss developed over more than the declared window of hours, which is ordinary desensitization BCSO:0328 rather than this class, refuses TRUE with fewer than two matched-input responses, and returns UNKNOWN rather than TRUE when illness severity or another covariate changed over the interval (A12). It additionally refuses an escalation proposal for a series it has marked TRUE with a depletion mechanism.

## 20. Falsifier
If repeated identical ephedrine boluses produced undiminished pressor responses in a patient with intact sympathetic innervation, the depletion account in field 8 would be wrong for that agent. If the loss of response in a series classified here were reliably restored by increasing the dose, the class would collapse into its parent, since the dose-independence of the loss is what the release definition uses to separate them.

## 21. Competency questions
- Did the response fall within minutes to hours over a few doses, at verified matched input?
- Would raising the dose restore the response, or is the limiting quantity something a higher dose cannot supply?
- Does a pause or a mechanistically different agent restore the effect?

## 22. Axiom bindings
- A07 Compensation distinction: holding output by escalating an agent whose responsiveness is falling preserves the number without resolving the deficit.
- A12 Uncertainty explicitness: a confounded series returns UNKNOWN rather than a tachyphylaxis label.
- A20 Nonresponse reassessment: adequate exposure followed by a falling response creates a reassessment obligation, and here escalation is specifically not the resolution.
- A45 Reference contextuality: the matched-input comparison needs a declared baseline, method and population.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0341.
- S2: Brunton LL and Knollmann BC (editors), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapter on adrenergic agonists, section on indirectly acting sympathomimetics and tachyphylaxis; edition and page to confirm.
- S3: Münzel T, Daiber A and Mülsch A, 2005, Explaining the phenomenon of nitrate tolerance, Circulation Research 97(7):618 to 628, doi:10.1161/01.RES.0000184694.03262.6d.
- S4: Lefkowitz RJ, 1998, G protein-coupled receptors III: new roles for receptor kinases and beta-arrestins in receptor signaling and desensitization, Journal of Biological Chemistry 273(30):18677 to 18680, doi:10.1074/jbc.273.30.18677.
- S5: Knuuti J, Wijns W, Saraste A et al., 2020, 2019 ESC guidelines for the diagnosis and management of chronic coronary syndromes, European Heart Journal 41(3):407 to 477; recommendation on nitrate-free intervals, page to confirm.
- S6: Lambden S, Creagh-Brown BC, Hunt J, Summers C and Forni LG, 2018, Definitions and pathophysiology of vasoplegic shock, Critical Care 22(1):174, doi:10.1186/s13054-018-2102-1.
- S7: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.

## 24. Known gaps and limitations
Release finding: the definition's time window, "within minutes to hours", does not cover nitrate tolerance cleanly, which develops over several hours to about a day of continuous exposure and is nonetheless called tachyphylaxis in every pharmacology source; either the window should read "minutes to about a day" or nitrate tolerance should be filed under the parent class. The record keeps nitrate tachyphylaxis here, following clinical usage, and marks the tension. Release finding: the class groups three mechanisms, substrate depletion, impaired bioactivation and rapid receptor uncoupling, whose only shared feature is rate and dose-independence; a profile computing with it must record which mechanism is proposed, since the countermeasure differs (change agent, pause, or accept a lower ceiling). Release finding: clinical "catecholamine tachyphylaxis" in prolonged shock is a system-level phenomenon with nitric oxide-mediated vasoplegia, acidaemia and relative vasopressin and cortisol deficiency contributing, and attributing a rising pressor requirement to this class alone is not supported [S6, moderate]. Relation wished for: "not overcome by", to express the dose-independence of the loss, which is the class's distinguishing clause and which no relation in this release captures; BCSOR:111 inhibits carries only the first half of it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
