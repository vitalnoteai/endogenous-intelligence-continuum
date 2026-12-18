---
id: BCSO:0527
label: Off-target effect
module: M20
parent: BCSO:0233
constraints: A01, A21, A16, A46
predicates: none
links:
  - BCSOR:026 BCSO:0519 | mediated by: the effect is mediated by binding at a target other than the intended one
  - BCSOR:018 BCSO:0531 | constrained by: selectivity at the concentration in use decides whether it occurs
  - BCSOR:028 BCSO:0149 | manifests as: an off-target effect presents clinically as an adverse effect when it is harmful
  - BCSOR:098 BCSO:0288 | has hazard: each off-target target carries its own hazard set
  - BCSOR:102 BCSO:0524 | indicator of: an unexplained off-target effect indicates an incomplete mechanism-of-action record
---
# BCSO:0527 Off-target effect

## 1. Identity
ID BCSO:0527, label Off-target effect, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0233 Outcome realization.
Frozen definition: "An effect resulting from the interaction of an agent with a target other than its intended one."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A realized outcome, classified by its causal route rather than by its valence: an off-target effect may be harmful, neutral or useful. Parent Outcome realization BCSO:0233 fits, and keeps this class distinct from the assessment of it (A46). [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the unintended target, and the effect: beta-2 blockade causing bronchoconstriction in a patient given a nominally beta-1-selective antagonist at a high dose; alpha-1 agonism in the renal and splanchnic beds from a vasopressor intended for systemic vascular tone; QT prolongation from hERG channel block by an agent whose intended target is elsewhere.
- On-target effect (BCSO:0549, Tier 2): arises at the intended target, whether wanted or not. The pair exists because the remedies differ: an on-target adverse effect needs a different mechanism or a lower dose, an off-target one needs a more selective agent [S1, high].
- Adverse effect BCSO:0149: valence, not route. Many off-target effects are adverse and some adverse effects are on-target; the two classifications cross-cut and conflating them is the error this class prevents.
- Selectivity BCSO:0531: the agent's disposition; the off-target effect is what happens when selectivity is insufficient at the concentration in use.
- Pharmacodynamic interaction BCSO:0407: two agents affecting each other's effect; an off-target effect involves one agent and two targets.
- Idiosyncratic and immune-mediated reactions: not off-target in this sense, because they do not arise from the agent's interaction with a second pharmacological target; the record should mark them separately.

## 4. Necessary conditions
- A declared intended target, since "other than its intended one" presupposes it (A16 supplies the declaration).
- An interaction with a second target, demonstrated or strongly inferred. Without it, an unexplained effect is not yet off-target, only unexplained.
- A realized effect, not a predicted one. A predicted off-target effect is a hazard BCSO:0288 until it occurs.

## 5. Required attributes
- `agent_ref`, `intended_target_ref`, `off_target_ref`, `effect_description` with observable and unit, `concentration_at_onset`, `selectivity_ref`, `valence` (harmful, neutral, beneficial), `reversibility`, `time` of onset and resolution (A02), `attribution_confidence`.

## 6. Connections
- is_a BCSO:0233 Outcome realization (frozen parent).
- mediated by (BCSOR:026) BCSO:0519 Binding: the second target must be engaged for the effect to arise.
- constrained by (BCSOR:018) BCSO:0531 Selectivity: the affinity or potency ratio, with the concentration reached, determines whether the second target is engaged at all.
- manifests as (BCSOR:028) BCSO:0149 Adverse effect: when harmful, it presents through the clinical adverse-effect vocabulary.
- has hazard (BCSOR:098) BCSO:0288 Hazard: each unintended target brings a characteristic hazard that must be in the monitoring plan.
- indicator of (BCSOR:102) BCSO:0524 Mechanism of action: an effect that no declared mechanism explains is a signal that the mechanism record is incomplete, usually through polypharmacology.
- Incoming: Pharmacological target BCSO:0529 and Selectivity BCSO:0531 bound it; Failure attribution BCSO:0436 uses it as one attribution category.

## 7. Domain profile bindings
Not warranted: external vocabularies code the clinical event (the bronchospasm, the arrhythmia), not the causal claim that it arose at an unintended target, which is the whole content of this class. [authoring judgment]

## 8. Physiological exemplar
A patient with asthma on a beta-1-selective antagonist such as metoprolol. Beta-1 selectivity is relative and concentration-dependent: as dose rises, beta-2 adrenoceptors are increasingly occupied and bronchoconstriction can follow, which is why cardioselective beta-blockers are described as cardioselective rather than cardiospecific and are used with caution in reversible airways disease [S1, high] [S2, moderate]. The intended target is the cardiac beta-1 receptor; the off-target is the airway beta-2 receptor; the effect is bronchoconstriction. Noradrenaline in shock illustrates the contrasting case: splanchnic and renal vasoconstriction arise at alpha-1 adrenoceptors, the same target intended for systemic vasoconstriction, so that effect is on-target and unwanted, not off-target, and a more selective agent would not avoid it [S3, moderate] [S1, high].

## 9. Failure and pathophysiology
Off-target effects appear as dose rises, since selectivity is a ratio and not a switch: an agent selective at therapeutic concentrations loses selectivity in overdose, in accumulation from impaired clearance, or in a patient whose exposure is higher than assumed [S1, high] [S4, high]. They are also unmasked by the patient: a target that is clinically silent in most people (beta-2 in a patient without airways disease) becomes consequential in a susceptible one. The reasoning failure is attributional: recording an off-target effect as an on-target one leads to abandoning a mechanism that was never at fault, and recording an on-target effect as off-target leads to a futile search for a more selective agent [S1, high].

## 10. Observables and measurement
Each off-target effect has its own observable: FEV1 or peak flow (L/min) for bronchoconstriction, corrected QT interval (ms) for hERG block, urine output (mL/kg/h) and lactate (mmol/L) for splanchnic hypoperfusion [S2, moderate] [S5, moderate]. Attribution is the harder measurement: concentration-dependence of onset, resolution on withdrawal, recurrence on rechallenge, and absence with a more selective agent of the same class [S4, high]. Limits: in a critically ill patient, several candidate causes coexist, so attribution confidence is usually low to moderate and should be recorded as such (A12-adjacent).

## 11. Temporal behaviour
Onset follows the exposure crossing the second target's engagement threshold, so it can appear hours into a steady infusion as accumulation proceeds, or minutes after a bolus [S4, high]. Resolution follows exposure for reversible interactions and target resynthesis for irreversible ones. Because selectivity is concentration-dependent, an off-target effect may come and go with dose titration while the agent itself is unchanged [S1, high].

## 12. Clinical reasoning use
Question: did this unwanted effect arise at the target we aimed at, or at another one? The answer chooses the remedy: a lower dose or a different mechanism for on-target, a more selective agent for off-target, and a changed monitoring plan either way. Ignoring the class means treating all adverse effects as a single category tied to the drug name, which cannot predict which effects will appear when dose rises or clearance falls [S1, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Cardioselectivity is relative: beta-1-selective antagonists are preferred where beta-2 blockade is undesirable, and their selectivity is lost at higher doses, which is label and textbook guidance rather than a trial result [Evidence: mechanistic] [S1, high] [S2, moderate]. Reviews of cardioselective beta-blockade in mild to moderate reversible airways disease have found small, usually clinically tolerable changes in FEV1, which is why the agents are not absolutely contraindicated; this is observational and meta-analytic rather than definitive [Evidence: observational] [S6, moderate]. Selectivity engineering rather than dose limitation is the general response to a recognised off-target effect [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
Collateral changes to unrelated capabilities from a parameter edit: an intervention aimed at one feature degrades a different behaviour because the edit touched a shared direction. The remedy is a more precise edit, not a weaker one. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With intended target T1 (affinity K1) and unintended target T2 (affinity K2), the occupancy ratio at concentration C is f1/f2 = [C/(C + K1)]/[C/(C + K2)], which approaches 1 as C rises far above both constants: selectivity erodes with concentration. The off-target effect appears once f2 crosses the engagement threshold f2* of the second target's response, that is once C > K2·f2*/(1 - f2*), so the margin between intended and off-target action is a concentration window, not a property of the drug alone [S7, high] [S1, high].

## 16. Parameters and ranges
- affinity at the intended target | K1 | per agent-target pair, in concentration units | mol/L | [S7, high]
- affinity at the unintended target | K2 | per agent-target pair, in concentration units | mol/L | [S7, high]
- selectivity ratio | S | K2/K1, > 1 favouring the intended target | dimensionless | [S7, high]
- occupancy threshold at which the second target's response becomes detectable | f2* | response- and tissue-specific, often a few percent to tens of percent | dimensionless | [authoring judgment]
- concentration at which the off-target effect appears | C_off | K2·f2*/(1 - f2*) | mol/L | [S7, high]

## 17. Computational realization
An `OffTargetEffect` record `{agent_ref, intended_target_ref, off_target_ref, effect_ref, observable, concentration_at_onset, attribution_confidence, valence, reversibility, t_onset, t_resolution}`, written as a realized outcome rather than as a property of the agent. RT05 (semantic validator) refuses an off-target record with no intended target declared and refuses to classify an effect as off-target with no second target named, holding it as "unexplained effect" instead; RT11 (monitor) carries the off-target observables in the harm channel alongside benefit (A21), and raises the engagement-threshold concentration as a dosing boundary; RT09 (assurance kernel) treats a crossed off-target threshold as a safety input; RT07 reopens the mechanism set when an effect has no declared route (P017). [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. An off-target effect is an adverse-response input to P017 ReassessmentRequired, whose triggers include adverse and paradoxical response, and it bears on P007 ActionAdmissible through the safety term when a planned escalation would cross the off-target engagement concentration [S8, high]. Its attribution, being an assessment, must be kept separate from the realization itself (A46).

## 19. Executable check
`classify_effect(agent, effect, targets)` returns on-target, off-target or unexplained with a confidence. It refuses to return off-target without a named second target and a plausibility argument from concentration and affinity; refuses to classify an immune or idiosyncratic reaction as off-target; refuses to treat an effect arising at the intended target as off-target merely because it is unwanted; and refuses to drop an unexplained effect, which must be retained as an open mechanism question.

## 20. Falsifier
If a more selective agent with the same action at the intended target, at matched intended-target occupancy, produced the same effect, the effect is not off-target. If the effect persisted when the named second target was absent or blocked, the named route is wrong. Conversely, if the effect's threshold concentration tracked the second target's affinity across several agents, the off-target attribution is supported.

## 21. Competency questions
- Did this effect arise at the intended target or at another, and what is the evidence either way?
- At what concentration does the second target become engaged, and is the current regimen near it?
- Would a more selective agent remove this effect, or is it inherent to the mechanism?

## 22. Axiom bindings
- A01 Contextualized identity: the off-target claim is relative to a declared intended target and system.
- A16 Intervention rationale: the intended target must be declared for the class to apply at all.
- A21 Adverse response monitoring: off-target observables are monitored concurrently with benefit.
- A46 Outcome realization distinction: the realized off-target effect, its assessment and its attribution are distinct objects.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, selectivity and beta-adrenoceptor antagonists (chapter and page to confirm).
- S2: Metoprolol tartrate tablets, US prescribing information, DailyMed, National Library of Medicine; warnings on bronchospastic disease and relative cardioselectivity (label version and revision date to confirm).
- S3: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; warnings on reduced organ perfusion and extravasation (label version and revision date to confirm).
- S4: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and drug toxicity chapters (edition and page to confirm).
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: Salpeter S, Ormiston T and Salpeter E, 2005, Cardioselective beta-blockers for reversible airway disease, Cochrane Database of Systematic Reviews, issue 4, CD002992; effect sizes not re-extracted for this record.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P007 and P017.

## 24. Known gaps and limitations
Release finding: the definition is silent on valence, which is correct, but the module places this class under Outcome realization while its sibling On-target effect BCSO:0549 sits at Tier 2; a Tier 1 record therefore cannot link to the class it is defined against, and the distinction has to be carried in prose. Second finding: the definition's "interaction with a target other than its intended one" excludes immune-mediated and idiosyncratic reactions, which many clinicians would call off-target; the profile must say so explicitly or the class will be over-applied. Third: there is no relation in this release for "arises at", so BCSOR:026 mediated by carries the causal route, which is weaker than the claim being made. Wanted links: BCSOR:033 BCSO:0549 On-target effect, Tier 2; BCSOR:117 BCSO:0554 Polypharmacology, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
