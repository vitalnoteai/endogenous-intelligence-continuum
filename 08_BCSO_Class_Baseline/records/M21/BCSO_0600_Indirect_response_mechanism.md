---
id: BCSO:0600
label: Indirect response mechanism
module: M21
parent: BCSO:0116
constraints: A14, A10, A31
predicates: none
links:
  - BCSOR:007 BCSO:0017 | the mechanism is characterized by a response state variable R with a zero-order production rate kin and a first-order loss rate kout
  - BCSOR:018 BCSO:0742 | constrained by: the delay and persistence of the effect are set by the turnover of the response variable, not by the agent's kinetics
  - BCSOR:071 BCSO:0227 | the response lags exposure: peak effect follows peak concentration by a latency set by kout
  - BCSOR:011 BCSO:0303 | the mechanism is estimated by fitting an indirect-response (turnover) dynamical model to concentration and response data
  - BCSOR:025 BCSO:0582 | contributes to: the mechanism shapes the exposure-response relationship, producing counter-clockwise hysteresis
---
# BCSO:0600 Indirect response mechanism

## 1. Identity
ID BCSO:0600, label Indirect response mechanism, module M21 Pharmacokinetics & Exposure, parent BCSO:0116 Mechanism (RC-3.0 Tier 2 addition).
Definition: "PK/PD mechanism in which an agent modulates the production or loss rate of a response variable rather than the variable directly."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A mechanism: a causal structure linking exposure to response through the turnover of an intermediate variable. Parent Mechanism (BCSO:0116) fits. The record also carries the model form that represents it. [authoring judgment]

## 3. Scope and distinctions
An instance is a claim that one agent's effect on one response variable in one system runs through the variable's production or loss: warfarin inhibiting synthesis of vitamin K-dependent clotting factors; corticosteroids suppressing cortisol production; a diuretic increasing loss of a body-water pool.
- Effect compartment BCSO:0596: delay caused by distribution to the biophase; the effect is a direct function of biophase concentration. Test: after a step change in exposure, does the delay depend on the response variable's turnover (indirect) or on a distribution rate constant ke0 independent of the response (effect compartment)?
- Concentration-response relationship BCSO:0520: direct, instantaneous link from concentration to effect. Indirect response is a mechanism whose steady-state concentration-response may look direct but whose time course does not.
- Mechanism of action BCSO:0524: the target interaction (warfarin inhibits VKORC1); the indirect response mechanism is how that interaction propagates to the observed variable over time.
- Turnover BCSO:0742: the continuous replacement process the agent acts on.

## 4. Necessary conditions
- A response variable with its own production and loss (turnover).
- The agent changes kin or kout, not R itself. If the agent sets R directly, the mechanism is direct.
- A response time course that lags exposure even when the biophase is in rapid equilibrium with plasma.

## 5. Required attributes
- `agent_ref`, `response_variable_ref`, `affected_rate` (kin or kout), `direction` (stimulation or inhibition), `kin`, `kout`, `drug_function` (Imax/IC50 or Emax/EC50), `baseline_R0`, `model_ref`, `evidence_refs[]`.

## 6. Connections
- is_a BCSO:0116 Mechanism (parent).
- has state variable (BCSOR:007) BCSO:0017 State variable: the response R.
- constrained by (BCSOR:018) BCSO:0742 Turnover: kout sets onset and offset time.
- has latency (BCSOR:071) BCSO:0227 Latency: delay from exposure to effect.
- estimated by (BCSOR:011) BCSO:0303 Dynamical model: the four basic indirect-response models.
- contributes to (BCSOR:025) BCSO:0582 Exposure-response relationship.

## 7. Domain profile bindings
Not warranted: indirect response is a modelling mechanism with no external terminology code; pharmacometric model libraries name it but are not domain profiles.

## 8. Physiological exemplar
Warfarin inhibits vitamin K epoxide reductase, reducing synthesis (kin) of factors II, VII, IX and X; the INR rises only as existing factors decay, with factor half-lives of about 60 h (II), 4 to 6 h (VII), 24 h (IX) and 48 to 72 h (X) [S1, moderate]. Full anticoagulant effect therefore lags warfarin exposure by days [S1, high]. In the shared shock case the class does not fit noradrenaline, whose pressor effect follows plasma concentration within minutes; vascular tone is not built up by turnover. [authoring judgment]

## 9. Failure and pathophysiology
The reasoning failure is reading the lag as nonresponse and escalating dose (warfarin over-anticoagulation days later), or reading persisting effect after stopping as ongoing exposure. A second failure is fitting an effect-compartment model to an indirect response, which misplaces the delay and mispredicts the response to a dose change. [S2, moderate] In critical illness, turnover itself can change (impaired hepatic synthesis), altering onset and offset. [authoring judgment]

## 10. Observables and measurement
Serial measurement of exposure and response; a plot of response against concentration shows counter-clockwise hysteresis [S3, high]. Distinguishing an indirect response from an effect compartment needs response after different dose sizes: for indirect responses, time to peak effect shifts later with larger doses, whereas for an effect-compartment model it does not [S2, moderate].

## 11. Temporal behaviour
Onset and offset are governed by kout (time scale about 1/kout); the new steady state of R is approached in about 4 to 5 response half-lives (ln2/kout) [S2, high]. Effect persists after exposure ends until R returns to baseline. [authoring judgment]

## 12. Clinical reasoning use
Question: why is the effect delayed (or prolonged) despite adequate exposure? The why_needed draft is borne out: the class explains delay independent of distribution [S2, high]. Ignoring it leads to premature dose escalation and to misjudged washout. [authoring judgment]

## 13. Intervention and pharmacological evidence
Warfarin initiation and adjustment are paced by INR response over days rather than by plasma level, consistent with the indirect mechanism [Evidence: guideline] [S1, high]. The four basic indirect-response models are established from pharmacodynamic modelling studies [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
Modulating a learning or decay rate rather than setting a parameter directly: changing the learning rate or weight decay of a model, whose weights then drift toward a new equilibrium over many updates; or changing the replenishment rate of a token bucket rather than its fill. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
dR/dt = kin × (1 ± H(C)) − kout × (1 ± H(C)) × R, with only one of the two rates modulated in each of the four basic models: inhibition of kin (I), inhibition of kout (II), stimulation of kin (III), stimulation of kout (IV). H(C) = Imax·C/(IC50 + C) or Emax·C/(EC50 + C). Baseline R0 = kin/kout [S2, high].

## 16. Parameters and ranges
- response baseline | R0 | kin / kout | unit of the response variable | [S2, high]
- response turnover half-life | t_half_R | ln2 / kout, response-specific | h | [S2, high]
- factor II (prothrombin) half-life | t_half_FII | about 60 | h | [S1, moderate]
- factor VII half-life | t_half_FVII | 4 to 6 | h | [S1, moderate]

## 17. Computational realization
A `MechanismModel(kind=indirect_response, affected_rate, H)` linked to a kinetic model. RT07 (reasoning engine) simulates R(t) after a dose change and returns the earliest time at which response can be judged; RT05 (semantic validator) refuses a nonresponse judgment made before that time; RT11 (monitor) schedules response measurement accordingly. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It sets the observation window used by P017 ReassessmentRequired (nonresponse may only be judged after the turnover delay) and supports P018 MechanismMatched when the hypothesized mechanism is synthesis inhibition. [authoring judgment]

## 19. Executable check
Given concentration and response series, the check fits direct, effect-compartment and indirect models and reports which explains the data. It refuses an indirect-response claim without a declared affected rate, refuses kout ≤ 0, and refuses a nonresponse verdict earlier than about three response half-lives after a dose change.

## 20. Falsifier
If, after doses of different size, the time of peak effect did not shift with dose and the delay matched a single distribution rate constant, the response would be better described by an effect compartment, and the claim that it is indirect would be wrong for that agent and response.

## 21. Competency questions
- Is the delay between exposure and effect caused by distribution or by turnover of the response variable?
- When can the response to this dose change be judged, and how long will the effect persist after stopping?
- Which rate (production or loss) does the agent act on?

## 22. Axiom bindings
- A14 Causal-claim burden: the mechanism names its model (which rate, which drug function).
- A10 Mechanism/evidence distinction: the mechanism is kept separate from the hysteresis data that support it.
- A31 Boundary-condition obligation: the basic models assume constant kin and kout apart from drug action; disease-altered turnover is a stated limit.

## 23. Source register
- S1: Bristol-Myers Squibb, COUMADIN (warfarin sodium) tablets, US prescribing information, clinical pharmacology and dosage sections (revision to confirm).
- S2: Dayneka NL, Garg V and Jusko WJ, 1993, Comparison of four basic models of indirect pharmacodynamic responses, Journal of Pharmacokinetics and Biopharmaceutics 21(4):457 to 478.
- S3: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: the class sits in M21 Pharmacokinetics but is a pharmacodynamic mechanism; M20 would be a more natural home. The parent Mechanism is right. The definition limits the class to an agent; endogenous messengers acting on turnover (thyroid hormone on metabolic rate) would fit equally. The record does not cover transit-compartment or precursor-pool variants. Relation wished for: "acts on rate of" from an agent to a turnover process, so that BCSOR:121 modulates (gain, threshold, set point) need not be stretched to cover rate modulation. BCSOR:126 does not apply at class level.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only, not independently reviewed or tested.
