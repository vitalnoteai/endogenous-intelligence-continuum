---
id: BCSO:0407
label: Pharmacodynamic interaction
module: M09
parent: BCSO:0146
constraints: A14, A21, A12, A39
predicates: none
links:
  - BCSOR:026 BCSO:0524 | mediated by: the interaction works through the mechanisms of action of the agents, at a shared target or a downstream pathway
  - BCSOR:028 BCSO:0095 | manifests as: the interaction shows itself in an altered effect (bradycardia, blunted tachycardia, unopposed vasoconstriction)
  - BCSOR:098 BCSO:0289 | has hazard: some combinations create a hazardous state neither agent produces alone (complete heart block, hypertensive crisis)
  - BCSOR:121 BCSO:0521 | modulates: one agent changes the effect the other can produce at its target, which is the observable face of altered efficacy
---
# BCSO:0407 Pharmacodynamic interaction

## 1. Identity
ID BCSO:0407, label Pharmacodynamic interaction, module M09 Intervention & Treatment Logic, release parent BCSO:0146 Interaction.
Release definition (RC-3.0 draft, Tier 1): "Interaction in which agents modify each other's effect at targets or downstream mechanisms without changing exposure."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational entity between two or more agents (or an agent and a state), characterized by altered effect at unchanged exposure. Parent Interaction fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the agents, the target or pathway where the effects meet, the direction (additive, synergistic, antagonistic) and the evidence that exposure is unchanged: a patient on chronic metoprolol given noradrenaline for septic shock, where beta-1 blockade removes noradrenaline's inotropic and chronotropic contribution while its alpha-1 vasoconstriction is unaffected [S2, high].
- Pharmacokinetic interaction BCSO:0408: one agent changes the other's exposure. Test: is the concentration of the victim drug changed? If yes, PK (possibly as well as PD).
- Interaction BCSO:0146 (parent): includes resource, feasibility and process interactions with no pharmacological target.
- Adverse effect BCSO:0149: a harm; a PD interaction may produce one but is the relation, not the harm.
- Agonist BCSO:0517 and Antagonist BCSO:0518: roles of single agents at a target; a PD interaction is what happens when two such agents are present together.

## 4. Necessary conditions
- Two or more agents (or an agent and a modifying state) present over overlapping intervals.
- The effect of at least one differs from that predicted for it alone, under a declared reference model.
- Exposure of each is unchanged by the other. If exposure changes, the interaction is at least partly pharmacokinetic.

## 5. Required attributes
- `agents[]`, `site` (shared target, same pathway, opposing physiological systems), `direction` (additive, synergistic, antagonistic, sub-additive), `reference_model`, `magnitude` with uncertainty, `exposure_unchanged_evidence`, `management` (avoid, monitor, choose another agent, bypass), `severity`.

## 6. Connections
- is_a Interaction BCSO:0146 (release parent, M09).
- mediated by (BCSOR:026) BCSO:0524 Mechanism of action: beta-1 adrenoceptor antagonism meeting beta-1 agonism.
- manifests as (BCSOR:028) BCSO:0095 Manifestation: a heart rate that does not rise with noradrenaline or with hypovolaemia.
- has hazard (BCSOR:098) BCSO:0289 Hazardous state: AV block with beta-blocker plus verapamil.
- modulates (BCSOR:121) BCSO:0521 Efficacy: the beta-blocker lowers the cardiac effect noradrenaline can produce; see field 24 on whether this is efficacy or effect.

## 7. Domain profile bindings
Not warranted: drug interaction knowledge bases code pairs of drugs, not this mechanism class, and the binding belongs to a medication profile.

## 8. Physiological exemplar
Noradrenaline acts on alpha-1 receptors (vasoconstriction) and beta-1 receptors (inotropy, chronotropy) [S2, high]. Under beta-1 blockade the beta-1 part is reduced and the response becomes predominantly vasoconstrictor. With a non-selective beta-blocker, adrenaline produces unopposed alpha-mediated hypertension and reflex bradycardia [S2, high]. Beta-blockers combined with verapamil or diltiazem add negative chronotropic and dromotropic effects and can produce severe bradycardia or AV block [S2, high]. In septic shock, esmolol titrated to a heart rate of 80 to 94 beats/min was studied in one single-centre trial, where noradrenaline requirements fell; this deliberate PD combination is not established practice [S3, moderate].

## 9. Failure and pathophysiology
PD interactions fail patients through added toxicity on a shared pathway (bradycardia, sedation, QT prolongation), through loss of therapeutic effect (antagonism at the target), and through masking: beta-blockade hides compensatory tachycardia, so shock index and heart rate understate the severity of haemorrhage [S4, moderate]. The reasoning failure is reading the blunted signal as normal [authoring judgment].

## 10. Observables and measurement
Effect observables at unchanged exposure: heart rate response to noradrenaline, MAP-dose relation, ECG intervals. Exposure is checked to exclude PK interaction where levels can be measured [S2, high]. Combination effects are judged against a reference model (Loewe additivity or Bliss independence) [S5, moderate].

## 11. Temporal behaviour
A PD interaction lasts while both agents are present at effective levels; for a long-acting oral beta-blocker it persists for hours after the last dose, and for esmolol (half-life about 9 minutes) it resolves within about half an hour of stopping [S2, high].

## 12. Clinical reasoning use
Question: is the effect of this drug altered by another drug at the effect level, so that the dose-response, the monitoring signals or the safety margin are different? Ignoring the class misreads a blunted heart rate as absence of shock, and adds negative chronotropes into heart block [authoring judgment].

## 13. Intervention and pharmacological evidence
Management of PD interactions is by avoiding the combination, choosing an agent acting through another pathway, or bypassing the blocked receptor (glucagon raises cardiac cAMP independently of beta receptors in beta-blocker toxicity) [Evidence: mechanistic] [S2, high]. Esmolol for rate control in septic shock reduced noradrenaline requirement in a single-centre RCT [Evidence: RCT] [S3, moderate].

## 14. Non-biological realization
Two controllers acting on the same actuator with conflicting steering signals, for example a cooling policy and a power-capping policy both modifying fan speed, so that each one's effect differs from what it would do alone while neither one's input is changed. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
With exposures C_A, C_B unchanged by co-administration, the observed joint effect E_AB is compared with a reference E_ref(C_A, C_B) from a declared model: Bliss E_ref = E_A + E_B − E_A E_B (fractional effects), or Loewe C_A/EC_x,A + C_B/EC_x,B = 1 at the effect level x. Interaction index I = E_AB / E_ref, with I > 1 synergy, I < 1 antagonism, I ≈ 1 additivity [S5, moderate].

## 16. Parameters and ranges
- esmolol elimination half-life | t_half,esm | about 9 | min | [S2, high]
- heart rate target in the esmolol septic shock trial | HR_target | 80 to 94 | beats/min | [S3, moderate]
- interaction index boundary for additivity | I_add | 1 | dimensionless | [S5, moderate]

## 17. Computational realization
A `PharmacodynamicInteraction` relation between active agents, with site, direction and management. RT08 (planner) checks proposed agents against active ones; RT09 (assurance kernel) treats a high-severity PD interaction as a contraindication unless an authorized exception exists; RT05 (semantic validator) flags observables masked by an active interaction (heart rate under beta-blockade) and refuses to read them as normal. [authoring judgment]

## 18. Predicate roles
Not warranted: no predicate names pharmacodynamic interactions; they reach P007 ActionAdmissible only through its safety and contraindication terms, as for the parent class.

## 19. Executable check
`pd_interaction(a, b)` refuses to classify an interaction as pharmacodynamic when the victim's exposure is known to change (it must be classed as PK or mixed); refuses a direction label (synergy, antagonism) without a declared reference model; and refuses a heart-rate-based compensation signal while a beta-blocker interaction is active.

## 20. Falsifier
If, under co-administration with a beta-1 blocker at unchanged noradrenaline exposure, the heart rate and inotropic response to noradrenaline were unchanged, the interaction asserted in this record would be false.

## 21. Competency questions
- Does another active agent alter this drug's effect without changing its level?
- Which monitored signals are masked by the interaction?
- Is the combination additive, synergistic or antagonistic, under which reference model?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a masked signal is not normal.
- A14 Causal-claim burden: the interaction states its mechanism and reference model.
- A21 Adverse response monitoring: interactions add harms that must be watched.
- A39 Model-error allowance: combination effects outside the reference model are model inadequacy, not noise.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0407.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill, chapters on adrenergic agonists and antagonists; edition and page to confirm.
- S3: Morelli A, Ertmer C, Westphal M et al., 2013, Effect of heart rate control with esmolol on hemodynamic and clinical outcomes in patients with septic shock: a randomized clinical trial, JAMA 310(16):1683 to 1691.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock chapter (beta-blockers and the tachycardic response); edition and page to confirm.
- S5: Tallarida RJ, 2001, Drug synergism: its detection and applications, Journal of Pharmacology and Experimental Therapeutics 298(3):865 to 872.

## 24. Known gaps and limitations
Release finding: the definition says "agents", but the beta-blockade masking of haemorrhage tachycardia is an agent-state interaction; that belongs to Agent-condition interaction BCSO:0411 (Tier 2; wanted link: is_a sibling, and BCSOR:027 moderated by BCSO:0411). BCSOR:121 modulates to Efficacy BCSO:0521 is approximate: a competitive antagonist shifts potency rather than efficacy, and only non-competitive antagonism lowers maximal effect; wanted links to Pharmacological antagonism BCSO:0551, Synergy BCSO:0427, Additivity BCSO:0410 and Combination reference model BCSO:0414 (all Tier 2). The why_needed draft [S1, high] (additive, synergistic, antagonistic effects managed differently from PK) is borne out. Relations wished for: "perpetrator of / victim of" (the Tier 2 role classes BCSO:0416 and BCSO:0417 exist but need a relation).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
