---
id: BCSO:0417
label: Interaction victim
module: M09
parent: BCSO:0173
constraints: A14, A21
predicates: none
links:
  - BCSOR:110 BCSO:0574 | role of: the victim role is borne by an administered agent whose exposure or effect is changed
  - BCSOR:003 BCSO:0408 | the victim participates in a pharmacokinetic interaction as the agent whose exposure changes
  - BCSOR:003 BCSO:0407 | the victim participates in a pharmacodynamic interaction as the agent whose effect changes at unchanged exposure
  - BCSOR:027 BCSO:0607 | the size of the victim's exposure change is moderated by the fraction of its clearance carried by the affected pathway
  - BCSOR:018 BCSO:0152 | constrained by: how much an exposure change matters is set by the width of the victim's therapeutic window
---
# BCSO:0417 Interaction victim

## 1. Identity
ID BCSO:0417, label Interaction victim, module M09 Intervention & Treatment Logic, release parent BCSO:0173 Role.
Release definition (RC-3.0 draft, Tier 2): "Role of the agent whose exposure or effect is altered by a perpetrator."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role realized within a declared interaction and borne by an agent. Parent Role fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the bearer, the interaction, the perpetrator, the pathway, the victim's dependence on it (fraction of clearance) and its window. Metoprolol is a sensitive CYP2D6 substrate and so a victim of strong CYP2D6 inhibitors such as paroxetine [S2, high]. Noradrenaline is a pharmacodynamic victim of beta-1 blockade: its beta-1 inotropic and chronotropic component is blunted while its alpha-1 effect is not [S3, high].
- Interaction perpetrator BCSO:0416: the complementary role.
- Administered agent BCSO:0574: the bearer; a drug is a victim only within a named interaction.
- Pathway-specific clearance BCSO:0607: the parameter that sets PK victim sensitivity.
- Therapeutic window BCSO:0152: sets clinical sensitivity; a sensitive substrate with a wide window may need no action, while a moderate change in a narrow-window victim can be dangerous [S1, high].

## 4. Necessary conditions
- A declared interaction with a perpetrator.
- A pathway or target through which the victim's exposure or effect depends on what the perpetrator changes.
- Overlapping presence of victim and perpetrator.

## 5. Required attributes
- `bearer_ref`, `interaction_ref`, `perpetrator_ref`, `pathway`, `f_m` (fraction of clearance via the pathway) or `effect_component` affected, `sensitivity_class` (sensitive, moderate sensitive), `therapeutic_window_ref`, `expected_change` (AUC ratio or effect change), `management`.

## 6. Connections
- is_a Role BCSO:0173 (release parent, M11).
- role of (BCSOR:110) BCSO:0574 Administered agent: metoprolol, noradrenaline.
- participates in (BCSOR:003) BCSO:0408 Pharmacokinetic interaction.
- participates in (BCSOR:003) BCSO:0407 Pharmacodynamic interaction.
- moderated by (BCSOR:027) BCSO:0607 Pathway-specific clearance: the f_m of the victim.
- constrained by (BCSOR:018) BCSO:0152 Therapeutic window: window width decides whether the change matters.

## 7. Domain profile bindings
Not warranted: victim status is a role within a drug pair, encoded as pair entries in interaction knowledge bases rather than as a concept code.

## 8. Physiological exemplar
In the shock case, noradrenaline is a pharmacodynamic victim of chronic metoprolol (blunted beta-1 response) and, if shock lowers its clearance, a pharmacokinetic victim of the state, though its short half-life and titration to MAP absorb the exposure change [S3, high] [S4, moderate] [authoring judgment]. Heart rate, as a compensation signal, is a downstream victim of beta-blockade, which masks tachycardia in haemorrhage [S5, moderate].

## 9. Failure and pathophysiology
A victim fails when the exposure change pushes it out of its window: toxicity when a narrow-window victim's clearance pathway is inhibited, loss of effect when induced. Sensitivity depends on f_m: a drug cleared 90 percent by one pathway can show about a 10-fold rise under complete inhibition, while one cleared 50 percent can at most double [S6, high].

## 10. Observables and measurement
Victim exposure (AUC, trough) with and without the perpetrator, or its effect at measured exposure; index-substrate sensitivity: a sensitive substrate shows an AUC increase of at least 5-fold with a strong inhibitor, a moderate sensitive substrate 2 to under 5-fold [S7, high].

## 11. Temporal behaviour
The victim's exposure moves to a new steady state over 4 to 5 of its own new half-lives after the perpetrator's effect starts; with inhibition the half-life lengthens, so the new steady state is approached more slowly [S8, high].

## 12. Clinical reasoning use
Question: which of this patient's drugs will change exposure or effect when this perpetrator is added or removed, and does the change cross its window? Ignoring the role treats every interaction as equal; the why_needed draft notes correctly that victim sensitivity depends on pathway fraction and window width [S1, high].

## 13. Intervention and pharmacological evidence
Substrate sensitivity classes by AUC change with strong index inhibitors are regulatory definitions [Evidence: guideline] [S7, high]. The f_m relation for the maximal AUC change follows from clearance additivity [Evidence: mechanistic] [S6, high]. Management: reduce or monitor the victim dose, or choose a victim not dependent on the pathway [Evidence: mechanistic] [S8, high].

## 14. Non-biological realization
A service whose latency depends mostly on one shared resource (a database the noisy neighbour also hits): the more of its work goes through that resource, the more it suffers. The release note names a process suffering interference [S1, high]. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Victim AUC ratio under a reversible inhibitor: AUC_i/AUC = 1 / ( f_m/(1 + [I]/K_i) + (1 − f_m) ); maximum under complete inhibition 1/(1 − f_m) [S6, high]. Clinical sensitivity: the change matters if C_ss × AUC ratio crosses the upper edge of the therapeutic window [authoring judgment].

## 16. Parameters and ranges
- AUC increase with a strong inhibitor defining a sensitive substrate | R_sens | at least 5 | fold | [S7, high]
- AUC increase with a strong inhibitor defining a moderate sensitive substrate | R_mod_sens | 2 to under 5 | fold | [S7, high]
- fraction of victim clearance through the affected pathway | f_m | 0 to 1 | dimensionless | [S6, high]
- maximum victim AUC ratio under complete inhibition | R_max | 1/(1 − f_m) | fold | [S6, high]

## 17. Computational realization
A role assignment inside an `Interaction` record (`victim: {bearer, pathway, f_m, window_ref, expected_change}`). RT08 (planner) ranks interactions by expected change relative to window; RT11 (monitor) schedules victim levels or effect checks over its new time to steady state; RT05 (semantic validator) refuses a victim record without a pathway or effect component. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names the victim role; a victim pushed out of its window reaches P007 ActionAdmissible and P017 ReassessmentRequired through its own regimen and response records.

## 19. Executable check
`victim_risk(v)` refuses to grade a PK victim without f_m or a sensitivity class; refuses to grade any victim without its therapeutic window; and refuses to label a victim "not affected" because its exposure change is small when its window is narrower than that change.

## 20. Falsifier
If a drug classed as a sensitive CYP2D6 substrate showed no material AUC increase with strong CYP2D6 inhibitors, its victim role here would be wrong; if victims with large f_m did not show larger changes than victims with small f_m under the same perpetrator, the sensitivity model would be wrong.

## 21. Competency questions
- Which active drugs are victims of this perpetrator, through which pathway, with what f_m?
- Does the expected change push the victim out of its therapeutic window?
- How long until the victim reaches its new steady state?

## 22. Axiom bindings
- A14 Causal-claim burden: the victim role names the pathway through which the change is caused.
- A21 Adverse response monitoring: a victim pushed toward toxicity or loss of effect must be monitored.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0417.
- S2: US Food and Drug Administration, Drug Development and Drug Interactions: Table of Substrates, Inhibitors and Inducers (fda.gov); access date to confirm.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapters on adrenergic agonists and antagonists; edition and page to confirm.
- S4: Smith BS, Yogaratnam D, Levasseur-Franklin KE, Forni A and Fong J, 2012, Introduction to drug pharmacokinetics in the critically ill patient, Chest 141(5):1327 to 1336.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock chapter; edition and page to confirm.
- S6: Rowland M and Matin SB, 1973, Kinetics of drug-drug interactions, Journal of Pharmacokinetics and Biopharmaceutics 1(6):553 to 567.
- S7: US Food and Drug Administration, 2020, Clinical Drug Interaction Studies: Cytochrome P450 Enzyme- and Transporter-Mediated Drug Interactions, Guidance for Industry (January 2020).
- S8: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition restricts the bearer to an agent, but physiological variables can be "victims" of interactions in the same sense (heart rate as a compensation signal masked by beta-blockade); the record keeps the agent reading and notes the signal case in field 8. Relation wished for: "perpetrator of / victim of" between the two role bearers. The sensitivity threshold numbers are FDA definitions; other regulators use similar but not identical cut-points.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
