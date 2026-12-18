---
id: BCSO:0585
label: Accumulation
module: M21
parent: BCSO:0014
constraints: A02, A21, A39
predicates: none
links:
  - BCSOR:027 BCSO:0578 | accumulation is moderated by the elimination half-life relative to the dosing interval
  - BCSOR:027 BCSO:0402 | accumulation is moderated by the dosing regimen's dose and interval
  - BCSOR:027 BCSO:0016 | accumulation is moderated by system state: renal or hepatic impairment lengthens half-life and raises the ratio
  - BCSOR:044 BCSO:0307 | precedes: under a fixed regimen accumulation proceeds until steady state is reached
  - BCSOR:025 BCSO:0579 | accumulation contributes to the exposure reached under repeated dosing
  - BCSOR:098 BCSO:0288 | accumulation carries the hazard of toxicity when exposure rises above the therapeutic window
  - BCSOR:025 BCSO:0356 | accumulation of an agent or metabolite beyond elimination capacity contributes to toxic injury
---
# BCSO:0585 Accumulation

## 1. Identity
ID BCSO:0585, label Accumulation, module M21 Pharmacokinetics & Exposure, parent BCSO:0014 Process (RC-3.0 Tier 2 addition).
Definition: "Increase in exposure with repeated administration when the dosing interval is short relative to elimination half-life, quantified by an accumulation ratio."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A process (the rise of exposure across successive doses), summarized by a quantity (the accumulation ratio R). Parent Process (BCSO:0014) fits the process reading; the ratio itself is a kinetic parameter that this record carries in fields 15 and 16. [authoring judgment]

## 3. Scope and distinctions
An instance is the build-up of one agent (or metabolite) in one patient under one repeated regimen: oral metoprolol every 12 hours rising to a plateau over the first day.
- Steady state BCSO:0307: the plateau accumulation approaches; accumulation is the path to it. Test: is exposure still rising from dose to dose?
- Cumulative exposure BCSO:0592: the integral of exposure over time, which grows with any dosing; accumulation is an increase in the level per dose. Test: does the per-interval peak or trough rise?
- Toxic injury BCSO:0356: a possible consequence; accumulation can be intended (reaching a therapeutic level).
- Continuous infusion: the approach to plateau under an infusion is the same kinetics, but the definition is phrased for repeated administration. [authoring judgment]

## 4. Necessary conditions
- Repeated administration (or continuing input) of the same agent.
- A dosing interval short enough relative to half-life that the agent remains from earlier doses (R above 1).
- A time index across doses (A02).

## 5. Required attributes
- `agent_ref`, `regimen_ref` (dose, interval tau), `t_half` or `k`, `R` (accumulation ratio, with the metric it refers to: AUC, Cmax or Cmin), `doses_given`, `fraction_of_steady_state`, `regime` (renal, hepatic function), `interval`.

## 6. Connections
- is_a BCSO:0014 Process (parent).
- moderated by (BCSOR:027) BCSO:0578 Elimination half-life: R depends on tau relative to t1/2.
- moderated by (BCSOR:027) BCSO:0402 Dosing regimen: the interval is chosen in the regimen.
- moderated by (BCSOR:027) BCSO:0016 System state: kidney injury lengthens the half-life of renally excreted agents and metabolites.
- precedes (BCSOR:044) BCSO:0307 Steady state.
- contributes to (BCSOR:025) BCSO:0579 Exposure.
- has hazard (BCSOR:098) BCSO:0288 Hazard: unintended build-up above the therapeutic window.
- contributes to (BCSOR:025) BCSO:0356 Toxic injury.

## 7. Domain profile bindings
Not warranted: accumulation ratios are reported under several metric-specific names, and no single clean code was confirmed for this record.

## 8. Physiological exemplar
Noradrenaline, half-life about 2.4 minutes, reaches its plateau within minutes of a rate change and does not accumulate between rate changes in any clinically relevant sense [S1, high]. Oral metoprolol tartrate given twice daily (half-life about 3 to 7 hours [S2, moderate]) has an accumulation ratio of about 1.1 to 1.4 by R = 1/(1 − e^(−kτ)) with τ = 12 h [authoring judgment, computed from S2 and S3]. Esmolol itself does not accumulate (half-life about 9 minutes), but its acid metabolite, half-life about 3.7 hours and renally excreted, does accumulate during prolonged infusion and in renal impairment [S4, moderate]. Morphine-6-glucuronide accumulates in kidney failure [S5, moderate].

## 9. Failure and pathophysiology
Accumulation becomes harmful when elimination falls (acute kidney injury, liver failure, hypoperfusion in shock) while the regimen stays the same, or when an active metabolite with a longer half-life than its parent builds up unnoticed [S5, moderate] [S6, moderate]. The reasoning failure is judging safety from the first dose: the first-dose level understates the steady-state level by the factor R. [authoring judgment]

## 10. Observables and measurement
R is measured as the ratio of AUC over a dosing interval at steady state to AUC over the first interval (or of Cmax or Cmin ratios), from serial levels, or predicted from k and τ [S3, high]. Trough levels rising from dose to dose show ongoing accumulation [S3, high].

## 11. Temporal behaviour
About 50 percent of the steady-state level after one half-life of dosing, about 94 percent after four and about 97 percent after five, independent of interval [S3, high]. Accumulation restarts whenever elimination slows. [authoring judgment]

## 12. Clinical reasoning use
Question: how much higher will exposure be at steady state than after the first dose, and when will it get there? Ignoring it leads to toxicity days into therapy (renally excreted drugs and metabolites in AKI), or to declaring a drug ineffective before it has accumulated to its working level. [authoring judgment] A loading dose (BCSO:0420) is used when the delay to plateau is unacceptable [S3, high].

## 13. Intervention and pharmacological evidence
Reducing dose or extending the interval of renally excreted drugs in renal impairment, to prevent accumulation, is standard labelling practice [Evidence: guideline] [S3, high]. Avoiding morphine in kidney failure because its active glucuronide accumulates rests on PK studies [Evidence: observational] [S5, moderate].

## 14. Non-biological realization
Build-up of a queue or cache when arrivals outpace eviction: repeated prompts injected faster than a decaying memory forgets them, so the effective influence rises toward a plateau set by arrival rate over decay rate. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
For linear kinetics, k = ln2 / t1/2. After n doses of D at interval τ: C_n(t) = C_1(t)·(1 − e^(−n·k·τ))/(1 − e^(−k·τ)). Accumulation ratio at steady state R = 1/(1 − e^(−k·τ)). Average steady-state concentration Css,avg = F·D/(CL·τ). Fraction of steady state after time t of regular dosing: 1 − e^(−k·t). [S3, high]

## 16. Parameters and ranges
- accumulation ratio | R | 1/(1 − e^(−k·τ)) | dimensionless | [S3, high]
- metoprolol elimination half-life | t_half_metoprolol | about 3 to 7 | h | [S2, moderate]
- metoprolol tartrate twice-daily dosing interval | tau_metoprolol | 12 | h | [S2, moderate]
- metoprolol accumulation ratio at 12-hour dosing | R_metoprolol_q12h | about 1.1 to 1.4 | dimensionless | [authoring judgment]
- esmolol acid metabolite elimination half-life | t_half_esmolol_acid | about 3.7 | h | [S4, moderate]
- fraction of steady state after 4 half-lives | f_ss_4 | 0.94 | dimensionless | [S3, high]

## 17. Computational realization
An `AccumulationProjection` computed from a regimen and a disposition model: `{agent_ref, regimen_ref, k, tau, R, predicted_Css, time_to_90pct}`. RT07 (reasoning engine) projects trough and peak to steady state; RT05 (semantic validator) refuses a safety claim based on first-dose levels when R is above about 1.2 and flags a regimen unchanged after a declared fall in renal function (A39, A21); RT06 (event-sourced state store) recomputes R when clearance changes. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It informs P017 ReassessmentRequired (whether exposure has reached its working level before nonresponse is declared) and adverse-effect monitoring of A21. [authoring judgment]

## 19. Executable check
`accumulation_ratio(t_half, tau)` refuses non-positive half-life or interval, refuses mismatched time units, refuses a linear R for an agent declared capacity-limited (BCSO:0590), and refuses a steady-state claim before about four half-lives have elapsed.

## 20. Falsifier
If trough levels of a linearly eliminated agent given at a fixed interval shorter than its half-life did not rise across the first several doses toward a plateau, or the plateau differed systematically from 1/(1 − e^(−kτ)) times the first-dose level, the representation in field 15 would be wrong for that agent.

## 21. Competency questions
- How much will this regimen's trough rise between the first dose and steady state?
- Has a fall in renal function started unintended accumulation of the drug or an active metabolite?
- Is a loading dose needed to avoid a long delay to plateau?

## 22. Axiom bindings
- A02 State-time binding: accumulation is defined across indexed doses and times.
- A21 Adverse response monitoring: accumulation is the usual route to delayed toxicity, so benefit and harm are monitored together.
- A39 Model-error allowance: half-life in organ failure differs from the healthy value used to plan the regimen.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology and dosage sections (revision to confirm).
- S3: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S4: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S5: Osborne R, Joel S, Grebenik K, Trew D and Slevin M, 1993, The pharmacokinetics of morphine and morphine glucuronides in kidney failure, Clinical Pharmacology and Therapeutics 54(2):158 to 167.
- S6: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.

## 24. Known gaps and limitations
Release finding: the definition is phrased for repeated administration only; the approach to plateau under continuous infusion (the vasopressor case) is the same kinetics and should be included ("repeated or continuing input"). The accumulation ratio is a kinetic parameter, which the parent Process does not carry; a Tier 3 child or a field in BCSO:0603 would hold it. The relation set has no "approaches" relation, so the link to Steady state uses BCSOR:044 precedes. Wanted link: a relation from accumulation to BCSO:0420 Loading dose ("offset by"), not in the release. The metoprolol R range is computed here, not quoted from a source.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
