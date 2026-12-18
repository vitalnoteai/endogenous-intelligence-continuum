---
id: BCSO:0441
label: Treatment-refractory state
module: M10
parent: BCSO:0016
constraints: A02, A11, A17, A20
predicates: none
links:
  - BCSOR:107 BCSO:0166 | violates: the state fails the response criterion after successive adequate standard interventions
  - BCSOR:102 BCSO:0141 | indicated by: in shock, a vasopressor dose above the profile threshold with the MAP target still unmet
  - BCSOR:105 BCSO:0456 | triggers: refractoriness triggers reassessment of diagnosis, mechanism or goals
  - BCSOR:030 BCSO:0114 | evidence against: the refractoriness assertion counts against the mechanism hypothesis the standard interventions were matched to
  - BCSOR:026 BCSO:0328 | mediated by: adrenergic receptor desensitization is one mechanism of catecholamine refractoriness
  - BCSOR:026 BCSO:0329 | mediated by: where the target is a population (microbes, tumour cells), heritable intervention resistance is one mechanism
  - BCSOR:038 BCSO:0128 | has prognosis: refractory shock carries short-term mortality above 50 percent
---
# BCSO:0441 Treatment-refractory state

## 1. Identity
ID BCSO:0441, label Treatment-refractory state, module M10 Response, Recovery & Prevention, parent BCSO:0016 System state.
Definition: "A state that has failed to respond to successive adequate standard interventions for the condition, warranting reassessment of diagnosis, mechanism or goals."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
A system state of an individual subject, time-indexed, defined by a history of failed adequate interventions. Parent BCSO:0016 System state fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the subject, condition, the standard interventions tried with dose and duration, the adequacy evidence for each, the response criterion failed and the time. Vasopressor-refractory shock: inadequate haemodynamic response to high-dose vasopressors [S1, high]; drug-resistant epilepsy: failure of adequate trials of two tolerated, appropriately chosen and used antiseizure drug schedules [S2, high]; refractory status epilepticus: seizures continuing after a benzodiazepine and a second-line agent [S3, high].
- Intervention resistance BCSO:0329: a heritable or persistent change in a target population that lowers an intervention's effect. It is one possible mechanism; this class is the individual subject's state, whatever the mechanism. The pressor case test found 0329 holding an individual patient's refractory-shock threshold that its definition excludes; this class is where that threshold belongs.
- Nonresponse BCSO:0150: one failed adequate trial; refractoriness requires successive failures of standard options.
- Implementation failure BCSO:0437: excluded; a trial that was not delivered is not adequate (A17, A20).
- Desensitization BCSO:0328: reversible target-level loss of response, another possible mechanism.
- Refractory state BCSO:0508: the excitable-media refractory period (a neuron or myocyte after firing); a homonym, unrelated.

## 4. Necessary conditions
- At least two successive standard interventions for the condition, or a standard intervention escalated to its accepted high-dose range.
- Each adequate: delivered at specified dose, route and duration, with exposure achieved (no implementation failure).
- Failure to meet the declared response criterion despite them.

## 5. Required attributes
- `subject_ref`, `condition_ref`, `interventions` (ordered, each with dose, duration and adequacy evidence), `response_criterion_ref`, `time` (A02), `threshold` used (for shock: noradrenaline-equivalent dose and MAP target), `mechanism_candidates` (A11).

## 6. Connections
- is_a BCSO:0016 System state (parent).
- violates (BCSOR:107) BCSO:0166 Response criterion: MAP 65 mmHg not reached [S4, high].
- indicated by (BCSOR:102) BCSO:0141 Dose or intensity: dose above the profile threshold.
- triggers (BCSOR:105) BCSO:0456 Reassessment: the definition's "warranting reassessment".
- evidence against (BCSOR:030) BCSO:0114 Mechanism hypothesis: refractoriness to agents matched to a mechanism (vasoplegia, P018) weighs against that mechanism or its sufficiency; alternatives (missed source, hypovolaemia, cardiac failure, adrenal insufficiency) return to the differential.
- mediated by (BCSOR:026) BCSO:0328 Desensitization: catecholamine hyporesponsiveness in septic shock [S5, moderate].
- mediated by (BCSOR:026) BCSO:0329 Intervention resistance: microbial or tumour resistance underlying a refractory infection or cancer.
- has prognosis (BCSOR:038) BCSO:0128 Prognosis: about 7 percent of critically ill patients develop refractory shock, with short-term mortality above 50 percent [S1, high].

## 7. Domain profile bindings
Not warranted: profiles code specific refractory conditions (drug-resistant epilepsy) but no generic refractory-state concept with an adequacy test.

## 8. Physiological exemplar
A patient with septic shock remains below MAP 65 mmHg despite source control, fluids and noradrenaline escalated to a high dose; refractory shock is commonly defined by a noradrenaline-equivalent dose above about 0.5 microgram/kg/min [S1, moderate], and the ATHOS-3 trial enrolled vasodilatory shock on more than 0.2 microgram/kg/min [S6, high]. Both are weight-based research and review thresholds, not label doses. The state warrants reassessment: is the infusion reaching the patient, is there an unrecognized source, cardiac dysfunction or adrenal insufficiency, and do goals of care still support escalation? [S1, high]

## 9. Failure and pathophysiology
Mechanisms include receptor desensitization and down-regulation, nitric oxide-mediated vasoplegia, relative vasopressin and corticosteroid deficiency, and acidosis [S5, moderate]. Reasoning failures: calling a state refractory when exposure was inadequate (a line failure, wrong concentration), or continuing to escalate the same agent rather than reassessing [S1, high].

## 10. Observables and measurement
The response variable against its criterion (MAP; seizure activity on EEG) together with the dose history, adequacy checks (line patency, infusion records, drug levels) and the sequence of standard agents tried [S1, high] [S3, high].

## 11. Temporal behaviour
Refractoriness is declared after a sequence; in shock over hours, in status epilepticus within an hour or less, in epilepsy over months to years [S2, high] [S3, high]. It can resolve when the mechanism is reversed (source control, steroid replacement) [authoring judgment].

## 12. Clinical reasoning use
Question: has this patient failed adequate standard treatment, so that diagnosis, mechanism or goals must be revisited? Ignoring the class leads to endless escalation of one agent, or to labelling a delivery failure as refractoriness [S1, high].

## 13. Intervention and pharmacological evidence
In vasodilatory shock on more than 0.2 microgram/kg/min noradrenaline-equivalent, angiotensin II raised MAP response at hour 3 compared with placebo (69.9 versus 23.4 percent) without a significant mortality difference [Evidence: RCT] [S6, high]. The Surviving Sepsis Campaign suggests adding vasopressin rather than escalating noradrenaline further, and corticosteroids for ongoing vasopressor requirement [Evidence: guideline] [S4, high]. In drug-resistant epilepsy, referral for surgical evaluation is recommended after two failed adequate drugs [Evidence: expert consensus] [S2, high].

## 14. Non-biological realization
An incident resistant to the standard runbook after successive correctly executed remediations, triggering escalation to a new strategy or a re-examination of the root-cause hypothesis. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Refractory(s, c, t) ⟺ |{a_i ∈ Standard(c) : Adequate(a_i) ∧ ¬MeetsCriterion(response(a_i), RC)}| ≥ n_c, or for an escalated single agent D(t) ≥ D_refractory ∧ x(t) ∉ R_target; consequence ReassessmentRequired = TRUE. n_c and D_refractory are profile values (n = 2 for drug-resistant epilepsy [S2, high]) [authoring judgment].

## 16. Parameters and ranges
- noradrenaline-equivalent dose commonly used to define refractory shock (weight-based, not a label dose) | D_refractory | above about 0.5 | microgram per kg per min | [S1, moderate]
- noradrenaline-equivalent dose for high-dose vasopressor shock in ATHOS-3 inclusion | D_highdose_ATHOS3 | above 0.2 | microgram per kg per min | [S6, high]
- MAP target unmet in refractory shock | MAP_target | 65 | mmHg | [S4, high]
- failed adequate drug schedules defining drug-resistant epilepsy | n_DRE | 2 | schedules | [S2, high]
- short-term mortality of refractory shock | M_refractory | above 50 | percent | [S1, high]

## 17. Computational realization
A `RefractoryState` assertion: subject, condition, ordered intervention history with adequacy evidence, threshold, criterion. RT05 asserts it only when every counted trial is adequate (no linked Implementation failure); RT11 opens a reassessment obligation (P017) over diagnosis, mechanism and goals; RT08 stops recommending further escalation of the same agent beyond the profile ceiling and checks the Intervention ceiling BCSO:0459. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It sets P017 ReassessmentRequired TRUE (nonresponse after adequate exposure, repeated). It reopens P018 MechanismMatched for the standard agents, since refractoriness is evidence against the matched mechanism or its sufficiency. P007 ActionAdmissible applies to any salvage therapy. [authoring judgment]

## 19. Executable check
`refractory(subject, condition, window)` refuses to count a trial without adequacy evidence or with a linked Implementation failure BCSO:0437, refuses a refractory assertion with fewer trials than the profile requires, and refuses a dose threshold comparison when the dose is not converted to noradrenaline-equivalent units with weight declared.

## 20. Falsifier
If patients classified refractory by this rule responded to continued escalation of the same standard agent at rates similar to non-refractory patients, the threshold or adequacy rule would be wrong.

## 21. Competency questions
- Has this patient failed successive adequate standard interventions?
- Were all counted trials adequately delivered?
- Which of diagnosis, mechanism or goals should be reassessed first?

## 22. Axiom bindings
- A02 State-time binding: refractoriness is asserted at a time after a sequence.
- A11 Differential preservation: alternative mechanisms reopen rather than being discarded.
- A17 Precondition enforcement: adequacy of each trial is a precondition for counting it.
- A20 Nonresponse reassessment: repeated nonresponse after adequate exposure creates the reassessment obligation.

## 23. Source register
- S1: Jentzer JC, Vallabhajosyula S, Khanna AK, Chawla LS, Busse LW and Kashani KB, 2018, Management of refractory vasodilatory shock, Chest 154(2):416 to 426, doi:10.1016/j.chest.2017.12.021; abstract read in this session (PMID 29329694: definition, about 7 percent incidence, mortality above 50 percent); the 0.5 microgram/kg/min threshold is from the full text, as used in BCSO:0329, page to confirm.
- S2: Kwan P, Arzimanoglou A, Berg AT et al., 2010, Definition of drug resistant epilepsy: consensus proposal by the ad hoc Task Force of the ILAE Commission on Therapeutic Strategies, Epilepsia 51(6):1069 to 1077, doi:10.1111/j.1528-1167.2009.02397.x.
- S3: Brophy GM, Bell R, Claassen J et al., 2012, Guidelines for the evaluation and management of status epilepticus, Neurocritical Care 17(1):3 to 23, doi:10.1007/s12028-012-9695-z.
- S4: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: International Guidelines for Management of Sepsis and Septic Shock 2021, Critical Care Medicine 49(11):e1063 to e1143, doi:10.1097/CCM.0000000000005337.
- S5: Levy B, Fritz C, Tahon E, Jacquot A, Auchet T and Kimmoun A, 2018, Vasoplegia treatments: the past, the present, and the future, Critical Care 22(1):52, doi:10.1186/s13054-018-1967-3.
- S6: Khanna A, English SW, Wang XS et al. (ATHOS-3 Investigators), 2017, Angiotensin II for the treatment of vasodilatory shock, New England Journal of Medicine 377(5):419 to 430, doi:10.1056/NEJMoa1704154; abstract read in this session (PMID 28528561).

## 24. Known gaps and limitations
Release finding: this is the class the pressor case test found missing; it holds the individual patient's refractory shock and its threshold D_refractory, which Tier 1 BCSO:0329 carries against its own definition. The lead should consider moving or aliasing the 0329 field 16 row here; the symbol and unit are the same. Refractory thresholds are not standardized (0.2 to 0.5 microgram/kg/min or more noradrenaline-equivalent in the literature) and are weight-based research thresholds, not label doses. "Successive adequate standard interventions" needs a profile per condition for what counts as standard and adequate. BCSOR:126 counteracts cannot start from a state, so the treatment-diagnosis link is made by evidence against BCSO:0114. The homonym with Refractory state BCSO:0508 should be noted in labels. Relation wished for: "refractory to" from a state to the interventions it failed, carrying their adequacy.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
