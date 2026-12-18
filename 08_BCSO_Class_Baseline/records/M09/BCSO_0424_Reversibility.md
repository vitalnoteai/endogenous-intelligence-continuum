---
id: BCSO:0424
label: Reversibility
module: M09
parent: Quality
constraints: A25, A36, A56
predicates: none
links:
  - BCSOR:117 BCSO:0133 | quality of: reversibility inheres in an intervention, as the extent and cost of undoing its effects
  - BCSOR:005 BCSO:0298 | reversibility is realized in a rollback, the corrective process that restores the prior state
  - BCSOR:080 BCSO:0243 | reversibility is expressed on a declared scale (full, partial, none) with the cost and time of reversal
---
# BCSO:0424 Reversibility

## 1. Identity
ID BCSO:0424, label Reversibility, module M09 Intervention & Treatment Logic, release parent Quality.
Release definition (RC-3.0 draft, Tier 2): "Extent and cost with which an intervention's effects can be undone to restore the prior state."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
Read as a quality of an intervention, graded by extent, cost and time of reversal. It behaves like a disposition, realized only when reversal is attempted (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance grades an intervention's effects as fully, partly or not reversible, with the means, cost and time. Stopping noradrenaline reverses its effect within minutes because its half-life is about 2.4 minutes [S2, high]. Unfractionated heparin is reversible by protamine [S3, high]; dabigatran by idarucizumab [S4, high]. Aspirin's antiplatelet effect is irreversible for the life of the exposed platelets, about 7 to 10 days, and is undone only by platelet turnover or transfusion [S3, high]. Splenectomy is irreversible.
- Damage reversibility BCSO:0347: whether an injury can heal. Reversibility here is a property of an intervention's effects.
- Irreversible antagonism BCSO:0542: a mechanism that makes a drug's effect irreversible at the receptor; one cause of low reversibility.
- Rollback BCSO:0298: the corrective process that realizes reversal.
- Invasiveness BCSO:0419: breach to reach the target; related but separate.
- Hysteresis BCSO:0286: the system may not return along the path it came, so reversing the intervention need not reverse the state.

## 4. Necessary conditions
- An intervention with effects on the system.
- A defined prior state to be restored.
- A grade of extent, plus the means, cost and time of reversal.

## 5. Required attributes
- `intervention_ref`, `extent` (full, partial, none), `means` (stop, antidote, procedure, turnover), `time_to_reversal`, `cost` (harm, resource), `prior_state_ref`, `hysteresis_flag` where the system does not return on stopping.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0133 Intervention.
- realized in (BCSOR:005) BCSO:0298 Rollback: reversal is the process that realizes the quality.
- has scale (BCSOR:080) BCSO:0243 Measurement scale.

## 7. Domain profile bindings
Not warranted: no clinical terminology grades intervention reversibility as a concept; antidote availability appears in drug references as product information.

## 8. Physiological exemplar
In the shock case, the agents differ sharply: noradrenaline's effect ends within about 10 minutes of stopping, given a half-life of about 2.4 minutes [S2, high]; esmolol's beta-blockade ends within about 30 minutes, given a half-life of about 9 minutes [S5, moderate]; chronic metoprolol persists for hours; aspirin taken before injury impairs platelet function for days [S3, high]. Haemorrhage control by splenectomy is irreversible and carries lifelong infection risk, which is weighed against embolization or observation in stable patients [authoring judgment].

## 9. Failure and pathophysiology
Failures: treating a reversible-looking intervention as safe when the system shows hysteresis (stopping a drug does not undo a regime shift it caused); missing that a reversal agent has its own harms (protamine reactions, thrombosis after reversal) [S3, high]; and deciding an irreversible step with the evidence and authority suited to a reversible one (A36) [authoring judgment].

## 10. Observables and measurement
Time for the effect to return to baseline after stopping or reversing (offset time, related to half-life for drugs), laboratory markers of reversal (aPTT after protamine, dilute thrombin time after idarucizumab), and whether the prior state was reached [S3, high] [S4, high].

## 11. Temporal behaviour
Reversal time ranges from minutes (short half-life infusions) to days (platelet turnover after aspirin) to never (resection) [S2, high] [S3, high]. Reversibility can fall with time: a reversible early state becomes fixed later (scarring, remodelling).

## 12. Clinical reasoning use
Question: if this intervention turns out to be wrong, can its effects be undone, how fast and at what cost? Ignoring the class lets irreversible steps be taken on the evidence threshold of reversible ones; the why_needed draft (weighs irreversible procedures, implants and organ removal in selection) holds [S1, high].

## 13. Intervention and pharmacological evidence
Protamine reverses unfractionated heparin [Evidence: mechanistic] [S3, high]. Idarucizumab rapidly and completely reversed dabigatran's anticoagulant effect in most patients in RE-VERSE AD [Evidence: observational] [S4, high]. Short half-life infusions are reversed by stopping [Evidence: mechanistic] [S2, high].

## 14. Non-biological realization
Undoability of an agent action: a reversible database transaction or a feature flag (instant rollback) versus a sent email or a deleted backup (irreversible), with irreversible actions gated by stronger review. The release note gives undoability as a gate for irreversible actions [S1, high]. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
For effect E(t) after the intervention stops at t_s, reversibility extent ρ = 1 − |E(∞) − E_0| / |E(t_s) − E_0| in [0, 1], reversal time t_rev = inf{t: |E(t) − E_0| ≤ ε}, and cost c_rev. For first-order offset, E decays with time constant set by the elimination half-life, t_rev ≈ 4 to 5 half-lives for near-complete return [S6, high] [authoring judgment].

## 16. Parameters and ranges
- noradrenaline mean half-life (offset after stopping) | t_half_NE | about 2.4 | min | [S2, high]
- esmolol elimination half-life | t_half_esmolol | about 9 | min | [S5, moderate]
- duration of aspirin's antiplatelet effect, set by platelet lifespan | t_rev_aspirin | about 7 to 10 | days | [S3, high]
- reversibility extent | rho | 0 to 1 | dimensionless | [authoring judgment]

## 17. Computational realization
An attribute on intervention options with extent, means, time and cost of reversal. RT09 (assurance kernel) requires higher authority and stronger evidence for options with extent "none" (A25, A36); RT08 (planner) prefers reversible options when evidence is uncertain; RT05 (semantic validator) refuses a reversibility claim on a system flagged for hysteresis without a state-return check (A56). [authoring judgment]

## 18. Predicate roles
No predicate names this class, so none is bound. It modulates the threshold that P007 ActionAdmissible applies through its authority and safety terms, and an irreversible option under UNKNOWN evidence is a case for P016 SafeAbstentionRequired.

## 19. Executable check
`reversibility_gate(option)` refuses an irreversible option without the authority level and evidence threshold the profile sets for irreversible actions; refuses a reversibility grade without means and time; and refuses to grade an intervention "reversible" on stopping alone when the profile flags hysteresis for the affected state.

## 20. Falsifier
If stopping a noradrenaline infusion did not return MAP toward its pre-infusion level within roughly 4 to 5 half-lives in a patient without other changes, the reversibility grade given to it here would be wrong.

## 21. Competency questions
- Can this intervention's effects be undone, by what means, how fast and at what cost?
- Does the system return to its prior state when the intervention is undone, or is there hysteresis?
- Does this option need the authority and evidence of an irreversible action?

## 22. Axiom bindings
- A25 Authority before mutation: irreversible high-consequence actions are gated by authority.
- A36 Reversibility awareness: irreversible interventions require stronger evidence and authority.
- A56 Regime awareness: reversing an intervention does not imply the system returns where it was.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0424.
- S2: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3 (as cited in the M21 records; not opened in this session).
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapters on blood coagulation and anticoagulant, antiplatelet drugs; edition and page to confirm.
- S4: Pollack CV Jr, Reilly PA, Eikelboom J et al., 2015, Idarucizumab for dabigatran reversal, New England Journal of Medicine 373(6):511 to 520.
- S5: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (as cited in the M21 records; revision to confirm).
- S6: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: parent Quality hides that reversibility is dispositional (realized only when reversal is attempted); BCSOR:005 realized in is used toward Rollback BCSO:0298, which strictly takes a function or disposition. Rollback's own parent is Corrective intervention, so the link fits the clinical antidote case less well than the computational one; a "Reversal" process class would help. Reversibility and Damage reversibility BCSO:0347 (M06) should cross-reference each other; no relation fits. The RE-VERSE AD citation is the 2015 interim analysis; the full cohort report (2017) was not cited.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
