---
id: BCSO:0353
label: Multiple subsystem dysfunction
module: M06
parent: BCSO:0080
constraints: A02, A03, A07, A37, A53
predicates: none
links:
  - BCSOR:044 BCSO:0085 | follows: the state follows a systemic insult such as sepsis, major trauma or haemorrhagic shock
  - BCSOR:026 BCSO:0279 | the spread from one subsystem to the next is mediated by coupling (heart-kidney, lung-heart, gut-liver)
  - BCSOR:026 BCSO:0759 | the state is sustained by shared mediators of the inflammatory response
  - BCSOR:037 BCSO:0126 | has severity: graded by a multi-organ score such as SOFA, 0 to 24
  - BCSOR:038 BCSO:0128 | has prognosis: mortality rises with the number of failing subsystems and the SOFA score and its trend
  - BCSOR:102 BCSO:0099 | indicated by: per-subsystem indicators (PaO2/FiO2, platelets, bilirubin, MAP and vasopressor dose, GCS, creatinine)
  - BCSOR:025 BCSO:0805 | contributes to viability cessation when dysfunction becomes irreversible
---
# BCSO:0353 Multiple subsystem dysfunction

## 1. Identity
ID BCSO:0353, label Multiple subsystem dysfunction, module M06 Dysfunction & Pathology, release parent BCSO:0080 Pathological state, tier 2.
Release definition (RC-3.0 draft): "Pathological state of concurrent, progressive dysfunction of several coupled subsystems after a systemic insult, sustained by shared mediators and inter-subsystem coupling."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A state of the whole system, time-indexed and evolving. Parent Pathological state fits; the propagation process that produces it is Cascade BCSO:0091. [authoring judgment]

## 3. Scope and distinctions
An instance names the systemic insult, the subsystems in dysfunction with their indicators and scores at each time, and the coupling or mediators sustaining it. Multiple organ dysfunction syndrome (MODS) after septic or haemorrhagic shock is the canonical instance.
- Cascade BCSO:0091: the propagation process. Test: this class is the state reached and sustained.
- Multimorbidity BCSO:0352: co-occurring conditions with separate causes. Test: one systemic insult and a shared trajectory here.
- Common-cause failure BCSO:0092: simultaneous failures from one cause. Test: here failures are also sustained by coupling between subsystems, not only by the cause.
- Decompensation BCSO:0074: loss of compensation in one regulatory domain; it may lead to this state.

## 4. Necessary conditions
- A systemic insult.
- Dysfunction of two or more coupled subsystems in the same interval.
- Progression or persistence sustained by shared mediators and coupling, not explained by separate independent causes.

## 5. Required attributes
- `insult_ref`, `subsystems[]` each with indicator values, subscore and time (A02), `total_score` with scoring system and version, `baseline_score` (pre-existing dysfunction), `trend`, `organ_support[]` (vasopressors, ventilation, renal replacement), `scale` (A53).

## 6. Connections
- is_a BCSO:0080 Pathological state (release parent).
- follows (BCSOR:044) BCSO:0085 Precipitating event.
- mediated by (BCSOR:026) BCSO:0279 Coupling and BCSO:0759 Inflammatory response.
- has severity (BCSOR:037) BCSO:0126 Severity: SOFA.
- has prognosis (BCSOR:038) BCSO:0128 Prognosis.
- indicated by (BCSOR:102) BCSO:0099 Indicator.
- contributes to (BCSOR:025) BCSO:0805 Viability cessation.
- Incoming: Resource-deprivation injury BCSO:0355 contributes to it.

## 7. Domain profile bindings
Not warranted: SOFA and MODS scores are instruments rather than codes, and no single SNOMED CT concept cleanly matches the coupled-state definition across profiles.

## 8. Physiological exemplar
Septic or haemorrhagic shock: hypoperfusion and inflammatory mediators produce concurrent lung (falling PaO2/FiO2), cardiovascular (vasopressor need), renal (rising creatinine, oliguria), hepatic (rising bilirubin), haematological (falling platelets) and neurological (falling GCS) dysfunction. SOFA scores each of these six systems 0 to 4, total 0 to 24 [S1, high]. Sepsis-3 defines organ dysfunction as an acute rise in SOFA of 2 points or more, associated with in-hospital mortality above 10 percent [S2, high]. The original consensus defined MODS as altered organ function in an acutely ill patient such that homeostasis cannot be maintained without intervention [S5, high].

## 9. Failure and pathophysiology
Shared mediators (cytokines, endothelial injury, microvascular thrombosis), shared hypoperfusion and organ cross-talk (ventilation raising right heart load, venous congestion worsening kidney function) sustain dysfunction after the initial insult is controlled [S5, moderate]. The reasoning failure is to manage each organ as if alone, or to read a stable MAP achieved with rising vasopressor dose as improvement (A07) [authoring judgment].

## 10. Observables and measurement
Per-system indicators and thresholds as defined in SOFA, including the cardiovascular subscore by MAP and vasopressor dose (noradrenaline above 0.1 microgram/kg/min scores 4) [S1, high]. Scores are sampled daily (worst value in 24 h); trends matter more than single values [S6, moderate]. Pre-existing organ dysfunction must be recorded as baseline [S2, high]. The Marshall Multiple Organ Dysfunction Score is an alternative six-system instrument [S3, high].

## 11. Temporal behaviour
Develops over hours to days after the insult; an increase in SOFA during the first 48 hours of ICU care predicts high mortality, while a falling score predicts survival [S6, moderate]. Recovery is slow and often incomplete (residual kidney dysfunction, critical illness weakness) [authoring judgment].

## 12. Clinical reasoning use
Question: how many coupled subsystems are failing, and is the trend worsening despite support? It drives escalation, source control, goals-of-care discussions and prognosis. Ignoring the coupling leads to organ-by-organ interventions that harm other organs (fluid for kidneys worsening lungs). [authoring judgment]

## 13. Intervention and pharmacological evidence
- Septic shock: noradrenaline is the first-line vasopressor, targeting an initial MAP of 65 mmHg [Evidence: guideline] [S4, high].
- Source control and early antimicrobials address the insult sustaining sepsis-associated MODS [Evidence: guideline] [S4, high].
- No therapy targeting the shared inflammatory mediators has been shown to reverse MODS in general [authoring judgment].

## 14. Non-biological realization
Cascading multi-service outage: a database slowdown increases retries, which overload the API tier, which exhausts the queue, so several coupled services fail together and keep each other down after the trigger ends [authoring judgment]. Mapping kind: structural (coupled failure sustained by shared load); TM0.

## 15. Mathematical representation
Subsystem dysfunction scores d_i(t) ∈ [0, 4] with dynamics dd_i/dt = a_i · m(t) + Σ_j c_ij · d_j − r_i · d_i, where m(t) is shared mediator load, c_ij ≥ 0 coupling from subsystem j to i, and r_i recovery. The state holds when at least two d_i exceed a declared threshold. With strong coupling, the largest eigenvalue of (C − R) can exceed zero, so dysfunction persists after m falls: the "sustained by coupling" clause [authoring judgment]. SOFA total = Σ_i d_i over six systems [S1, high].

## 16. Parameters and ranges
- SOFA subscore range per system | SOFA_i | 0 to 4 | points | [S1, high]
- SOFA total range | SOFA_tot | 0 to 24 | points | [S1, high]
- acute SOFA change defining organ dysfunction in sepsis | dSOFA_sepsis | 2 or more | points | [S2, high]
- noradrenaline dose for cardiovascular SOFA subscore 4 | NE_SOFA4 | above 0.1 | microgram/kg/min (weight-based, SOFA definition) | [S1, high]
- initial MAP target in septic shock | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
A `MultiSubsystemDysfunction` state object with per-subsystem subscores, total, baseline, trend and support list, versioned by time. RT04 (type and unit checker) refuses a SOFA cardiovascular subscore without vasopressor dose and unit; RT11 (monitor) computes daily change from baseline and raises escalation when the change reaches 2; RT05 (semantic validator) refuses "improving" when the score falls only because support was raised. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Multiple subsystem dysfunction in its source basis; it feeds P001 Viable and P004 Decompensated through the subsystem states and support requirements.

## 19. Executable check
`check_mods(state)` refuses a record with fewer than two subsystems in dysfunction, refuses a score without its system name, version and baseline, and refuses a cardiovascular subscore with no vasopressor dose recorded.

## 20. Falsifier
If, after the systemic insult, each subsystem's dysfunction evolved independently of the others (no coupling effect, no shared mediator signature), the state was concurrent independent failure, not multiple subsystem dysfunction as defined.

## 21. Competency questions
- How many subsystems are in dysfunction, and what is the trend from baseline?
- Is the score stable only because support was increased?
- Which coupling is sustaining dysfunction after the insult was controlled?

## 22. Axiom bindings
- A02 State-time binding: the state is a time series; daily scores and trends carry its meaning.
- A03 Observation-state separation: SOFA is an indicator of the state, not the state.
- A07 Compensation distinction: support (vasopressors, ventilation) can hold indicators in range while dysfunction persists.
- A37 Multi-scale consistency: organ scores do not determine cellular injury or the reverse.
- A53 Scale binding: the class is asserted at whole-system scale over named subsystems.

## 23. Source register
- S1: Vincent JL, Moreno R, Takala J et al., 1996, The SOFA (Sepsis-related Organ Failure Assessment) score to describe organ dysfunction/failure, Intensive Care Medicine 22(7):707 to 710.
- S2: Singer M, Deutschman CS, Seymour CW et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.
- S3: Marshall JC, Cook DJ, Christou NV et al., 1995, Multiple organ dysfunction score: a reliable descriptor of a complex clinical outcome, Critical Care Medicine 23(10):1638 to 1652.
- S4: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Bone RC, Balk RA, Cerra FB et al., 1992, Definitions for sepsis and organ failure and guidelines for the use of innovative therapies in sepsis (ACCP/SCCM Consensus Conference), Chest 101(6):1644 to 1655.
- S6: Ferreira FL, Bota DP, Bross A, Mélot C and Vincent JL, 2001, Serial evaluation of the SOFA score to predict outcome in critically ill patients, JAMA 286(14):1754 to 1758.

## 24. Known gaps and limitations
Release finding: "progressive" in the definition excludes a stable or recovering multi-organ state, though clinicians still call it MODS; "concurrent and sustained" would fit better. Wanted link: a support-dependence link to Support dependence BCSO:0440 ("sustained by support"), for which no relation fits. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
