---
id: BCSO:0549
label: On-target effect
module: M20
parent: BCSO:0233
constraints: A01, A16, A21, A46
predicates: none
links:
  - BCSOR:026 BCSO:0519 | mediated by: the effect is mediated by binding at the agent's intended target
  - BCSOR:018 BCSO:0524 | constrained by: the declared mechanism of action fixes which effects count as on-target
  - BCSOR:102 BCSO:0438 | indicator of: an on-target effect, wanted or not, is evidence that the intended target was engaged
  - BCSOR:028 BCSO:0149 | manifests as: when harmful it presents through the clinical adverse-effect vocabulary as a mechanism-based adverse effect
  - BCSOR:098 BCSO:0288 | has hazard: every intended target carries hazards that are inherent to engaging it
---
# BCSO:0549 On-target effect

## 1. Identity
ID BCSO:0549, label On-target effect, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0233 Outcome realization.
Frozen definition: "An effect resulting from the interaction of an agent with its intended target, whether therapeutic or adverse (mechanism-based)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A realized outcome classified by causal route and not by valence, the mirror image of Off-target effect BCSO:0527. The frozen parent Outcome realization BCSO:0233 fits and keeps the realized effect distinct from any assessment of it (A46). [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the intended target and the effect: noradrenaline causing splanchnic and renal vasoconstriction through the same alpha-1 adrenoceptors through which it raises systemic vascular resistance; metoprolol causing bradycardia and reduced contractility through the cardiac beta-1 receptor it was given to block; an anticoagulant causing bleeding through the coagulation factor it was given to inhibit.
- Off-target effect BCSO:0527: arises at a target other than the intended one. The pair exists because the remedies differ: an on-target adverse effect calls for a lower dose, a different mechanism or an accepted trade-off, while an off-target one calls for a more selective agent [S1, high].
- Adverse effect BCSO:0149: valence, not route. The two classifications cross-cut, and an adverse effect that is on-target is the hardest kind to engineer away, since it is the price of the mechanism.
- Expected response BCSO:0147 and Observed response BCSO:0148: the predicted and observed therapeutic change. A therapeutic on-target effect is usually the expected response realized; an adverse on-target effect is the same mechanism in a tissue where it is unwanted, so both come from one causal claim.
- Mechanism of action BCSO:0524: what makes "intended target" determinate. With no declared mechanism, nothing can be classified as on-target at all.
- Target engagement BCSO:0438: the fact of engagement. An on-target effect is one kind of evidence for it, which is why the pair is linked here rather than only in Occupancy BCSO:0548.
- Mode of action BCSO:0544: the system-level description. An effect can be attributed to a mode of action without a target being named, in which case this class does not yet apply.
- Idiosyncratic and immune-mediated reactions: not on-target in this sense, since they do not arise from the agent's interaction with its pharmacological target.

## 4. Necessary conditions
- A declared intended target, supplied by the intervention rationale (A16). Without it, "on-target" has no referent.
- An interaction with that target, demonstrated or strongly inferred at the exposure in use.
- A realized effect. A predicted mechanism-based effect is a hazard BCSO:0288 until it occurs.
- An effect whose causal path runs through that target, rather than through a second target or a non-pharmacological route.

## 5. Required attributes
- `agent_ref`, `intended_target_ref`, `effect_description` with observable and unit, `valence` (therapeutic, adverse, neutral), `tissue_ref` where the effect occurs in a tissue other than the intended one, `occupancy_or_exposure_at_onset`, `attribution_confidence`, `mechanism_ref`, `time` of onset and resolution (A02-adjacent), `dose_dependence`.

## 6. Connections
- is_a BCSO:0233 Outcome realization (frozen parent).
- mediated by (BCSOR:026) BCSO:0519 Binding: the intended target must be engaged for the effect to arise, which is what makes the class mechanism-based.
- constrained by (BCSOR:018) BCSO:0524 Mechanism of action: the declared target-level interaction is the boundary that separates on-target from off-target; change the declared mechanism and the classification of an effect changes with it.
- indicator of (BCSOR:102) BCSO:0438 Target engagement: an on-target effect, including an unwanted one, is clinical evidence that the agent reached and acted at its target, which is sometimes the only such evidence available.
- manifests as (BCSOR:028) BCSO:0149 Adverse effect: when harmful, the effect enters the clinical record through the adverse-effect vocabulary, where its route is usually not recorded, which is the gap this class fills.
- has hazard (BCSOR:098) BCSO:0288 Hazard: the hazards of engaging a target belong to the mechanism and are therefore predictable from it, unlike many off-target hazards.
- Incoming: Off-target effect BCSO:0527 is its counterpart and names it; Selectivity BCSO:0531 and Pharmacological specificity BCSO:0552 bound how much of an agent's effect can be on-target; Failure attribution BCSO:0436 uses the pair as attribution categories.

## 7. Domain profile bindings
Not warranted: external vocabularies code the clinical event, such as the bradycardia or the renal hypoperfusion, and not the causal claim that it arose at the agent's intended target, which is the whole content of this class. [authoring judgment]

## 8. Physiological exemplar
Noradrenaline infused for septic or haemorrhagic shock and titrated to a mean arterial pressure of 65 mmHg [S2, high]. The intended target is the alpha-1 adrenoceptor on vascular smooth muscle; the therapeutic effect is a rise in systemic vascular resistance and mean arterial pressure; and the splanchnic, renal and cutaneous vasoconstriction that may compromise regional perfusion arises at the same receptor in other beds. The second effect is on-target and unwanted: a more selective alpha-1 agonist would not avoid it, because the problem is not which receptor is engaged but where that receptor is [S1, high] [S3, moderate]. The contrast within the same patient makes the pair concrete: if a nominally beta-1-selective antagonist causes bronchospasm, the route is beta-2 and the effect is off-target BCSO:0527, and a more selective agent is the remedy; if the same antagonist causes bradycardia, the route is beta-1 and the effect is on-target, and only a lower dose, a different mechanism or acceptance of the trade-off will change it [S1, high] [S4, moderate].

## 9. Failure and pathophysiology
The characteristic failure is attributional, and it is costly in both directions. Recording an on-target adverse effect as off-target leads to a futile search for a more selective agent within the same mechanism, since no amount of selectivity removes an effect that comes from the target itself [S1, high]. Recording an off-target effect as on-target leads to abandoning a mechanism that was never at fault [S1, high]. A second failure is scale: the same target in two tissues produces wanted and unwanted effects, so an "on-target" label without a tissue is uninformative, and the remedy for the unwanted part is tissue-selective delivery rather than molecular selectivity [S5, high]. A third is the dose-response trap: on-target adverse effects usually rise monotonically with occupancy of the intended target, so they cannot be dissociated from benefit by titration unless the two tissues' concentration-response curves differ [S5, high].

## 10. Observables and measurement
Each on-target effect has its own observable: mean arterial pressure in mmHg and systemic vascular resistance for the therapeutic arm, urine output in mL/kg/h, lactate in mmol/L and splanchnic perfusion markers for the unwanted arm, heart rate per minute for beta-1 blockade [S2, high] [S3, moderate]. Attribution is the measurement that matters: concentration-dependence, resolution on withdrawal, recurrence on rechallenge and, decisively, the persistence of the effect with a more selective agent of the same mechanism [S5, high]. Limits: in a critically ill patient several candidate causes coexist, so attribution confidence is commonly low to moderate and must be recorded as such [authoring judgment].

## 11. Temporal behaviour
On-target effects appear and resolve with target engagement, so their time course is that of occupancy rather than of the clinical syndrome: within minutes for a titrated catecholamine infusion whose plasma half-life is about 2 to 3 minutes, over hours for an oral antagonist at steady state, and over target resynthesis time for an irreversible agent [S6, moderate] [S1, high]. Because the therapeutic and the unwanted arm share the target, they also share the time course, which is why an unwanted on-target effect cannot be outlasted by waiting [S5, high].

## 12. Clinical reasoning use
Question: did this unwanted effect come from the target we aimed at? If yes, the options are a lower dose, a different mechanism, tissue-selective delivery, or acceptance with monitoring; if no, a more selective agent is on the table [S1, high]. Ignoring the class collapses all adverse effects into "effects of the drug", which cannot predict which effects will worsen as the dose rises for benefit [S5, high]. In shock the specific use is to keep the trade-off explicit: the splanchnic cost of raising pressure is the same mechanism as the benefit, so the decision is a trade-off between outputs and not a search for a cleaner agent (A38-adjacent) [S2, high] [S3, moderate].

## 13. Intervention and pharmacological evidence
Vasopressor therapy in septic shock is titrated to a mean arterial pressure target rather than to a fixed rate, and guidance recognises that higher doses carry ischaemic risks that follow from the same adrenergic mechanism as the benefit [Evidence: guideline] [S2, high]. Product labelling for noradrenaline carries warnings about reduced organ perfusion and tissue ischaemia, which are mechanism-based and not impurities of selectivity [Evidence: guideline] [S3, moderate]. The general principle that mechanism-based adverse effects are addressed by dose, delivery or mechanism change rather than by selectivity engineering is expert consensus drawn from pharmacology [Evidence: expert consensus] [S5, high]. The specific prediction that an on-target adverse effect persists with a more selective agent of the same mechanism is mechanistic and is the class's own test [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
The consequences of modifying the feature one intended to modify, including the unwanted ones that come with it: steering a model away from a behaviour through the direction that genuinely encodes it, and losing the legitimate uses of that behaviour at the same time. The remedy mirrors the biological one, a smaller or more conditional edit rather than a more precise one, because precision was never the problem. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With one target and two tissues i, the effect in each tissue is E_i = E_max,i·f_occ/(K_i-weighted form), where f_occ = C_i/(C_i + K_D) uses the same K_D because the target is the same. The therapeutic index available from titration is therefore set entirely by differences between tissues, in local concentration C_i, in receptor density and in downstream amplification (tau_i), and not by affinity: the separation between benefit and on-target harm is max over C of [E_benefit(C) - E_harm(C)], which is zero when the two tissues' curves coincide. This is the formal statement of why an on-target adverse effect cannot be removed by selectivity: with one K_D there is one occupancy for a given concentration, and only tissue-level differences can separate the responses [S5, high] [S7, high].

## 16. Parameters and ranges
- equilibrium dissociation constant at the intended target, shared by the wanted and unwanted arms | K_D | per agent-target pair, in concentration units | mol/L | [S7, high]
- occupied fraction of the intended target, common to both arms | f_occ | C/(C + K_D) | dimensionless | [S7, high]
- transducer ratio in the tissue where the effect is wanted | tau | tissue-specific; higher means the benefit appears at lower occupancy | dimensionless | [S5, high]
- transducer ratio in the tissue where the same target's effect is unwanted | tau | tissue-specific; separation from benefit exists only if it differs | dimensionless | [S5, high]
- mean arterial pressure target defining the wanted on-target effect in septic shock | MAP_target | 65 | mmHg | [S2, high]
- urine output threshold used as one marker of the unwanted on-target arm in shock | UO_min | 0.5 | mL/kg/h | [S2, moderate]
- noradrenaline plasma half-life, which both arms share because they share the target | t_half_NA | about 2 to 3 | min | [S6, moderate]

## 17. Computational realization
An `OnTargetEffect` record `{agent_ref, intended_target_ref, tissue_ref, effect_ref, observable, valence, occupancy_at_onset, attribution_confidence, mechanism_ref, t_onset, t_resolution}`, written as a realized outcome and paired with the agent's declared mechanism rather than with its name. RT05 (semantic validator) refuses an on-target classification with no declared mechanism of action, and refuses to classify an effect as on-target when the causal path offered runs through a second target; RT07 propagates the shared occupancy to both arms, so a dose change updates benefit and mechanism-based harm together and never one alone; RT11 (monitor) places both arms on the same channel group with the same time base, so the trade-off is visible rather than discovered (A21); RT09 (assurance kernel) treats an on-target hazard as a property of the chosen mechanism, so substituting a more selective agent does not clear it; RT06 records the attribution separately from the realization (A46). [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. An on-target adverse effect is an input to P017 ReassessmentRequired, since an adverse response demands reassessment whether or not it was expected, and to P007 ActionAdmissible, where the admissibility of an escalation depends on a harm that rises with the same occupancy as the benefit [S8, high]. Because it is evidence of engagement, it also supports P018 MechanismMatched: an unwanted effect predicted by the declared mechanism and then observed is confirmatory of that mechanism, which is the one useful thing about it.

## 19. Executable check
`classify_effect(agent, effect, mechanism, targets)` returns on-target, off-target or unexplained with a confidence and a route. It refuses to return on-target without a declared mechanism of action and intended target; refuses to classify an immune or idiosyncratic reaction as on-target; refuses to recommend a more selective agent as a remedy for an effect classified as on-target; refuses to adjust one arm's predicted magnitude without adjusting the other when both run through the same occupancy; and refuses to drop an unexplained effect, which must remain an open mechanism question.

## 20. Falsifier
If a more selective agent acting at the same intended target, at matched occupancy, abolished the effect, the effect was not on-target. If blockade or absence of the intended target left the effect intact, the route is wrong. Conversely, if the effect's magnitude tracked occupancy of the intended target across agents of differing selectivity, the on-target attribution is supported. At class level: if mechanism-based adverse effects were routinely removable by selectivity engineering, the distinction from off-target effects would do no work.

## 21. Competency questions
- Did this unwanted effect arise at the target we aimed at, and what evidence separates that from the alternative?
- Can dose, delivery or timing separate the benefit from this effect, or do both arms share one occupancy curve?
- Is the effect predicted by the declared mechanism, and if so should it have been in the monitoring plan from the start?

## 22. Axiom bindings
- A01 Contextualized identity: the on-target claim is relative to a declared intended target, mechanism and system.
- A16 Intervention rationale: the intended target must be declared for the class to apply, and the rationale is where that declaration lives.
- A21 Adverse response monitoring: mechanism-based harms are predictable from the mechanism and so belong in the monitoring plan before they occur.
- A46 Outcome realization distinction: the realized effect, its assessment and its attribution are distinct objects and are recorded separately.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, selectivity, adrenergic transmission and adverse drug reactions (chapter and page to confirm).
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; warnings on reduced organ perfusion, ischaemia and extravasation (label version and revision date to confirm).
- S4: Metoprolol tartrate tablets, US prescribing information, DailyMed, National Library of Medicine; warnings on bradycardia and on bronchospastic disease (label version and revision date to confirm).
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and drug toxicity chapters, mechanism-based toxicity (edition and page to confirm).
- S6: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: the definition says "its intended target" but intent is a property of the intervention, not of the agent, and the same molecule is on-target for one indication and off-target for another; the class therefore depends on a declared Mechanism of action BCSO:0524 or Intervention rationale BCSO:0140 being present, and a record without one cannot be classified at all. Second finding: the definition does not mention tissue, yet most on-target adverse effects are the intended mechanism in an unintended place; "on-target, wrong tissue" is the commonest instance and the release has no vocabulary for it, so the record carries `tissue_ref` as an attribute. Third: the counterpart class Off-target effect BCSO:0527 is Tier 1 and records in its own field 24 that it could not link here while this class was out of scope; now that both are in scope the pair should be linked by the lead with a discrimination relation, which does not exist in this release, BCSOR:033 conflicts with being an epistemic relation about propositions rather than a sibling-contrast relation. Fourth: there is no relation for "arises at", so BCSOR:026 mediated by Binding carries the route claim, which is weaker than what is meant; the same gap is recorded in BCSO:0527. Wanted links: a sibling-contrast relation to BCSO:0527 Off-target effect, Tier 1; BCSOR:117 BCSO:0552 Pharmacological specificity, Tier 2, which is in scope but whose direction (quality of an agent, not of an effect) does not fit this class as bearer.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
