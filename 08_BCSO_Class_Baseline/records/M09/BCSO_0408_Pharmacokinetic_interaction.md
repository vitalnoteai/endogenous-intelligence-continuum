---
id: BCSO:0408
label: Pharmacokinetic interaction
module: M09
parent: BCSO:0146
constraints: A14, A34, A43, A45
predicates: none
links:
  - BCSOR:026 BCSO:0576 | mediated by: the interaction works through a disposition process (absorption, distribution, metabolism, excretion)
  - BCSOR:025 BCSO:0579 | contributes to: the interaction contributes to a changed exposure of the victim agent
  - BCSOR:098 BCSO:0288 | has hazard: raised exposure creates a toxicity hazard, lowered exposure a loss-of-effect hazard
  - BCSOR:097 BCSO:0577 | coupled to: the perpetrator agent or state is coupled to the victim's clearance, the parameter through which most interactions act
---
# BCSO:0408 Pharmacokinetic interaction

## 1. Identity
ID BCSO:0408, label Pharmacokinetic interaction, module M09 Intervention & Treatment Logic, release parent BCSO:0146 Interaction.
Release definition (RC-3.0 draft, Tier 1): "Interaction in which one agent or state alters the disposition of another, changing its exposure."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational entity between a perpetrator (agent or state) and a victim agent, characterized by changed exposure of the victim. Parent Interaction fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the perpetrator, the victim, the disposition process, the direction and the magnitude: propranolol reduces lidocaine clearance during continuous infusion, raising lidocaine concentrations [S2, moderate]; a strong CYP2D6 inhibitor (paroxetine, fluoxetine) raises exposure to metoprolol, a sensitive CYP2D6 substrate [S3, high]; shock, by reducing hepatic blood flow, lowers the clearance of high-extraction drugs [S4, moderate].
- Pharmacodynamic interaction BCSO:0407: effect changes at unchanged exposure. Test: does the victim's concentration change?
- Dose adjustment BCSO:0401: the response to a PK interaction, not the interaction.
- Clearance BCSO:0577: a parameter the interaction alters; the interaction is the relation between perpetrator and victim.

## 4. Necessary conditions
- A victim agent whose exposure can be defined.
- A perpetrator agent or state present over an overlapping interval.
- A change in the victim's disposition (absorption, distribution, metabolism, excretion) that changes its exposure.

## 5. Required attributes
- `perpetrator_ref` (agent or state), `victim_ref`, `process` (absorption, transporter, enzyme with name, protein binding, renal excretion, hepatic blood flow), `direction` (increase or decrease), `magnitude` (AUC ratio with uncertainty), `onset` and `offset` time course, `management`.

## 6. Connections
- is_a Interaction BCSO:0146 (release parent, M09).
- mediated by (BCSOR:026) BCSO:0576 Agent disposition process: hepatic metabolism by CYP2D6; hepatic blood flow-limited clearance.
- contributes to (BCSOR:025) BCSO:0579 Exposure: AUC of the victim rises or falls.
- has hazard (BCSOR:098) BCSO:0288 Hazard: lidocaine toxicity (seizures, arrhythmia) at raised levels.
- coupled to (BCSOR:097) BCSO:0577 Clearance: clearance is the parameter most interactions act through.
- Incoming: Dose adjustment BCSO:0401 responds to it.

## 7. Domain profile bindings
Not warranted: interaction knowledge bases code drug pairs and enzymes in a medication profile; the neutral class has no external code.

## 8. Physiological exemplar
Metoprolol is metabolized mainly by CYP2D6; strong CYP2D6 inhibitors increase metoprolol exposure, with more beta-blockade (bradycardia) [S3, high] [S5, high]. Propranolol reduced lidocaine clearance in healthy volunteers during continuous lidocaine infusion, attributed to reduced hepatic blood flow and enzyme inhibition [S2, moderate]. In shock, hepatic and renal hypoperfusion reduce the clearance of flow-dependent and renally eliminated drugs, a state-perpetrated PK interaction [S4, moderate].

## 9. Failure and pathophysiology
Increased exposure produces concentration-dependent toxicity; decreased exposure (enzyme induction, for example by rifampicin) produces loss of effect that is easily misread as nonresponse or resistance [S5, high]. The reasoning failure is responding with a dose change in the wrong direction, or titrating upward against a drug whose clearance is falling [authoring judgment].

## 10. Observables and measurement
Victim exposure: plasma concentration (mg/L), AUC (mg·h/L), Cmax, trough; where levels are unavailable, the time course of effect [S5, high]. The magnitude is reported as the AUC ratio with and without the perpetrator [S3, high].

## 11. Temporal behaviour
Enzyme inhibition acts within one to a few perpetrator half-lives; enzyme induction takes days to two weeks to develop and to wear off, because it depends on enzyme synthesis and turnover [S5, high]. A state perpetrator (shock) changes over hours as perfusion changes [S4, moderate].

## 12. Clinical reasoning use
Question: has another drug or the patient's state changed how much of this drug the body actually sees? Ignoring the class misreads toxicity as idiosyncrasy and loss of exposure as nonresponse [authoring judgment].

## 13. Intervention and pharmacological evidence
FDA classifies inhibitors by their effect on a sensitive substrate's AUC (strong at least 5-fold, moderate 2 to under 5-fold, weak 1.25 to under 2-fold) and lists sensitive substrates and inhibitors for each enzyme [Evidence: guideline] [S3, high]. Management is avoidance, dose adjustment, temporal separation (for absorption interactions) or level monitoring [Evidence: expert consensus] [S5, high].

## 14. Non-biological realization
One process altering how another input is ingested, stored or evicted: a background compaction job that slows cache eviction, so another service's cached data stays resident longer than its configured time to live. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Exposure ratio R = AUC_with / AUC_without. For reversible inhibition of an enzyme pathway carrying fraction f_m of the victim's clearance, R = 1 / (f_m / (1 + [I]/K_i) + (1 − f_m)), where [I] is the relevant inhibitor concentration and K_i its inhibition constant [S5, high].

## 16. Parameters and ranges
- AUC increase defining a strong inhibitor | R_strong | at least 5 | fold | [S3, high]
- AUC increase defining a moderate inhibitor | R_mod | 2 to under 5 | fold | [S3, high]
- AUC increase defining a weak inhibitor | R_weak | 1.25 to under 2 | fold | [S3, high]

## 17. Computational realization
A `PharmacokineticInteraction` relation from perpetrator (agent or state) to victim, with process, direction and AUC ratio. RT08 (planner) checks every proposed agent and every relevant state change (shock, AKI) against active agents; RT04 (type and unit checker) refuses exposure comparisons in incompatible units; RT09 (assurance kernel) requires a dose adjustment or exception when the predicted ratio exceeds the profile threshold. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names pharmacokinetic interactions; they reach P007 ActionAdmissible through safety terms and P017 ReassessmentRequired only by lowering exposure below adequacy.

## 19. Executable check
`pk_interaction(perpetrator, victim)` refuses an assertion with no named disposition process, refuses a direction without an exposure observation or a declared predictive model, and refuses to classify as PK an interaction where the victim's exposure is shown to be unchanged (that is PD).

## 20. Falsifier
If metoprolol AUC were unchanged under co-administration with a strong CYP2D6 inhibitor in extensive metabolizers, the interaction asserted here would be false.

## 21. Competency questions
- Does another agent or the patient's state change this drug's exposure, through which process, by how much?
- Is apparent nonresponse explained by lowered exposure from an inducer?
- What dose adjustment or separation is needed?

## 22. Axiom bindings
- A14 Causal-claim burden: the interaction names its process and model.
- A34 Semantic determinacy: magnitude is a typed ratio with its model.
- A43 Unit compatibility: exposure comparisons use compatible units.
- A45 Reference contextuality: inhibitor categories are defined against sensitive substrates under declared conditions.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0408.
- S2: Ochs HR, Carstens G and Greenblatt DJ, 1980, Reduction in lidocaine clearance during continuous infusion and by coadministration of propranolol, New England Journal of Medicine 303(7):373 to 377; title wording to confirm.
- S3: US Food and Drug Administration, Drug Development and Drug Interactions: Table of Substrates, Inhibitors and Inducers (fda.gov); access date to confirm.
- S4: Smith BS, Yogaratnam D, Levasseur-Franklin KE, Forni A and Fong J, 2012, Introduction to drug pharmacokinetics in the critically ill patient, Chest 141(5):1327 to 1336.
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapters on pharmacokinetics and drug metabolism; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition includes a state as perpetrator, which overlaps with Agent-condition interaction BCSO:0411 (Tier 2); a profile must decide where shock-altered clearance is filed (wanted link: BCSOR:027 moderated by BCSO:0411, Tier 2). Wanted links: Interaction magnitude BCSO:0433 (Tier 3) for the AUC ratio; Interaction perpetrator BCSO:0416 and victim BCSO:0417 (Tier 2) need a "role in interaction" relation. BCSOR:097 coupled to Clearance is approximate; BCSOR:121 modulates fits better but its domain is a modulator agent, not a relation. The why_needed draft [S1, high] (exposure-based management) is borne out.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
