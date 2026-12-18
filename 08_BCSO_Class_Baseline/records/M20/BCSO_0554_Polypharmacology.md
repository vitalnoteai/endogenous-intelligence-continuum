---
id: BCSO:0554
label: Polypharmacology
module: M20
parent: Quality
constraints: A01, A16, A21, A45, A48
predicates: none
links:
  - BCSOR:117 BCSO:0574 | quality of: multi-target action is borne by the administered agent, at a declared exposure
  - BCSOR:118 BCSO:0529 | has member: the target set is a listing of pharmacological targets, not a mereological whole
  - BCSOR:024 BCSO:0527 | causes: action at unintended targets is the usual route to off-target effects
  - BCSOR:025 BCSO:0524 | contributes to: a complete mechanism-of-action record must enumerate every contributing target
  - BCSOR:018 BCSO:0531 | constrained by: the affinity ratios across the target set bound which targets are engaged at a given exposure
---
# BCSO:0554 Polypharmacology

## 1. Identity
ID BCSO:0554, label Polypharmacology, module M20 Pharmacodynamics & Modulation, frozen parent Quality.
Frozen definition: "The action of a single agent on multiple targets, contributing to its therapeutic or adverse effects."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A quality of an agent, realized as a set of simultaneous actions. Unlike selectivity it is not a ratio but an enumeration with contributions, which is why the record models it as a target set with per-target parameters rather than as a scalar. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent and the targets with what each contributes: noradrenaline acting at alpha-1, alpha-2, beta-1 and to a lesser extent beta-2 adrenoceptors, so that its clinical effect in shock is vasoconstriction with added inotropy [S1, high] [S2, moderate]; carvedilol acting at beta-1, beta-2 and alpha-1 receptors; many kinase inhibitors acting across a panel of kinases where the therapeutic effect is attributed to a subset [S3, moderate].
- Selectivity BCSO:0531: the ratio between targets. Polypharmacology is the fact of several targets; selectivity is the arithmetic that decides which of them are engaged at a given exposure. Low selectivity usually implies polypharmacology at therapeutic exposure; high selectivity does not exclude it, since the second target may simply need a higher concentration.
- Pharmacological specificity BCSO:0552: the extent to which effects arise from one mechanism. Polypharmacology is the structural reason specificity is bounded, and the two are the negative and positive statements of the same situation.
- Off-target effect BCSO:0527: a realized consequence. Polypharmacology is a disposition of the agent; the effect is what happens when one of the additional targets is engaged where it matters.
- Mechanism of action BCSO:0524: the declared target-level interaction. For a polypharmacological agent, a single-target mechanism record is incomplete by construction, which is the main practical consequence of the class.
- Pharmacodynamic interaction BCSO:0407: two agents affecting each other's effect. Polypharmacology is one agent at several targets, and the distinction matters because the remedies differ, a different agent in one case and a different combination in the other.
- Combination therapy: several agents by design. Polypharmacology is several targets by one agent, which is why it is proposed as an alternative route to multi-target therapy in complex disease [S3, moderate].

## 4. Necessary conditions
- More than one target engaged at a shared, declared exposure range. Targets engaged only far above the therapeutic range belong in the hazard record rather than in a polypharmacology claim.
- A contribution to effect from more than one of them, therapeutic or adverse. Binding with no functional consequence is promiscuous binding, not polypharmacology in the definition's sense.
- Evidence per target, since the claim is an enumeration and each member needs its own warrant (A45).
- A declared system or tissue set, because the targets engaged depend on where the agent is distributed and on where the targets are expressed.

## 5. Required attributes
- `agent_ref`, `targets[{target_ref, K_D, action_type, tissue, contribution, evidence}]`, `exposure_range`, `intended_target_ref`, `system_ref`, `panel_breadth` (how many targets were screened, since the enumeration is bounded by the search), `assessed_at` version or date.

## 6. Connections
- is_a Quality (upper level, not one of the 300).
- quality of (BCSOR:117) BCSO:0574 Administered agent: the bearer is the agent as administered, since route and formulation decide which tissues and therefore which targets it reaches.
- has member (BCSOR:118) BCSO:0529 Pharmacological target: the target set is a listing, not a part-whole structure, which is exactly what the non-mereological membership relation is for in this release.
- causes (BCSOR:024) BCSO:0527 Off-target effect: where an additional target is engaged in a tissue where its effect is unwanted, the realized consequence is an off-target effect, and polypharmacology is its usual cause.
- contributes to (BCSOR:025) BCSO:0524 Mechanism of action: a mechanism record for such an agent must name every contributing target, and the absence of one is a known incompleteness rather than a simplification.
- constrained by (BCSOR:018) BCSO:0531 Selectivity: the affinity ratios across the set, with the exposure reached, decide which members are engaged, so selectivity is the filter through which polypharmacology becomes clinical.
- Incoming: Selectivity BCSO:0531, Mechanism of action BCSO:0524 and Off-target effect BCSO:0527 all record it as a wanted link from Tier 1; Pharmacological specificity BCSO:0552 is bounded by it; Agent-condition interaction BCSO:0411 and Pharmacodynamic interaction BCSO:0407 inherit its complications when two such agents are combined.

## 7. Domain profile bindings
Not warranted: drug terminologies code the substance and sometimes a mechanism class, but no clinical vocabulary carries an agent's target set with per-target contributions, which is the content of this class. [authoring judgment]

## 8. Physiological exemplar
Noradrenaline in septic or haemorrhagic shock. It is an agonist at alpha-1 adrenoceptors, which gives vasoconstriction and the rise in mean arterial pressure toward the 65 mmHg target; at beta-1 adrenoceptors, which adds inotropy and some chronotropy; at alpha-2 adrenoceptors, including presynaptic autoreceptors; and weakly at beta-2 [S1, high] [S2, moderate] [S4, high]. The therapeutic effect is therefore a composite, and three practical consequences follow. The response in a patient on a beta-1 antagonist is not simply reduced, it is reshaped, because one member of the target set is blocked and the others are not, so vasoconstriction persists while inotropy and chronotropy are blunted [S5, high] [S6, high]. The dose that reaches a pressure target cannot be read back as the dose that achieves any single receptor's occupancy. And the adverse effects, splanchnic and renal vasoconstriction, arrhythmia, arise from different members of the set, so they do not track one another as the dose rises [S2, moderate] [S1, high].

## 9. Failure and pathophysiology
The enumeration is always incomplete, bounded by what was screened, so a polypharmacology record is a lower bound on the target set and must say how broad the search was [S3, moderate]. The contributions are exposure-dependent, so the composition of the effect changes with dose: an agent that is effectively single-target at a low exposure becomes multi-target at a high one, and the clinical picture changes shape rather than scale [S7, high]. The contributions are also patient-dependent through expression and through co-administered agents that block individual members, which is the beta-blocked shock case [S5, high]. The reasoning failures are two: attributing a composite effect to the one target in the record, and treating the loss of one member's contribution as a loss of potency rather than as a change in the effect's composition [S1, high] [authoring judgment].

## 10. Observables and measurement
Target sets are characterised by broad in vitro panels, binding or activity profiling across families, reported as affinity or potency per target with the panel's composition stated; the measured quantity per member is K_D or IC50 in concentration units, and the clinically relevant derived quantity is the predicted occupancy of each member at the exposure in use [S3, moderate] [S8, high]. Functional contribution is established separately, by blocking individual members and observing which part of the effect is lost, which is the only direct evidence of contribution as opposed to engagement [S7, high]. Limits: panels are incomplete; in vitro affinities need free-concentration correction to predict in vivo engagement; and contribution in one tissue does not imply contribution in another [S3, moderate] [S7, high].

## 11. Temporal behaviour
Because the members have different affinities, the set engaged changes over the time course of exposure: during the rise after a bolus the highest-affinity members are engaged first and more join as concentration peaks, then drop out in reverse order as it falls, so the effect's composition has a trajectory within a single dose interval [S7, high]. Over longer times, differential tolerance across members reshapes the composite further, since desensitization is target- and tissue-specific [S1, high].

## 12. Clinical reasoning use
Question: which parts of this agent's effect come from which target, and what happens to the rest when one of them is blocked, saturated or desensitized? That is the question the class makes askable, and it is the one that explains why the effect of an agent can change shape rather than size. Ignoring it produces the composite-attribution error: recording a response as evidence for one mechanism when several contributed, and then predicting badly when one of them is removed [S1, high] [S7, high]. It also underlies repurposing, since an agent's additional targets are the basis for use in another condition, and adverse-effect prediction, since they are the basis for harm [S3, moderate].

## 13. Intervention and pharmacological evidence
Multi-target action is presented in the drug discovery literature as the rule rather than the exception, and as a deliberate design strategy in complex disease, with the caveat that an enumerated target set is bounded by the screening panel [Evidence: expert consensus] [S3, moderate]. For noradrenaline, labelling and textbooks describe combined alpha and beta adrenergic action as the basis of its haemodynamic effect, which is label-level and textbook evidence rather than trial evidence about the individual targets [Evidence: guideline] [S2, moderate] [S1, high]. Guideline practice titrates such an agent to a physiological target rather than to any single-target endpoint, which is the operational concession to polypharmacology [Evidence: guideline] [S4, high]. The prediction that blocking one member reshapes rather than scales the effect is mechanistic [Evidence: mechanistic] [S7, high].

## 14. Non-biological realization
One intervention affecting many circuits: a steering vector or a fine-tune that moves several superposed features at once, so the resulting behaviour change is a composite whose parts respond differently to further scaling and can be removed independently. The two engineering lessons match the clinical ones, that the effect's composition changes with intervention strength, and that an enumeration of affected features is bounded by the evaluation suite that looked for them. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With targets i, each with dissociation constant K_i, efficacy parameter tau_i in its tissue and response weight w_i on the composite output, the total effect at concentration C is E(C) = sum_i w_i·E_i(C) with E_i(C) = E_max,i·tau_i·f_occ,i/(1 + tau_i·f_occ,i) and f_occ,i = C/(C + K_i). Three structural consequences follow: the composite curve need not be sigmoid, since a sum of sigmoids with different K_i has a shallower and possibly multiphasic shape; the composition shares w_i·E_i/E changes with C, so attribution is exposure-specific; and blocking member j removes w_j·E_j and leaves the rest, which is the formal statement that the effect is reshaped rather than scaled. The partial sums are what a record must carry, since no scalar summarises the set [S8, high] [S7, high].

## 16. Parameters and ranges
- dissociation constant at each member of the target set | K_D | one per agent-target pair, in concentration units | mol/L | [S8, high]
- occupied fraction of each member at the exposure in use | f_occ | C/(C + K_D) per target | dimensionless | [S8, high]
- transducer ratio of each member in its own tissue | tau | one per target and tissue | dimensionless | [S7, high]
- number of targets with evidence of functional contribution at therapeutic exposure | n_targets | 2 or more by definition of the class; for noradrenaline the adrenoceptor subtypes engaged are alpha-1, alpha-2, beta-1 and weakly beta-2 | count | [S2, moderate]
- breadth of the panel across which the target set was screened | n_screened | per claim; the enumeration is a lower bound set by this number | count | [S3, moderate]
- share of the composite effect attributable to one member at a given exposure | w | w_i·E_i(C)/E(C), summing to 1 across the set | dimensionless | [S7, high]
- mean arterial pressure target to which a polypharmacological pressor is titrated in septic shock | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
A `Polypharmacology` record `{agent_ref, targets[{target_ref, K_D, action_type, tissue, tau, contribution, evidence}], exposure_range, intended_target_ref, n_screened, system_ref, assessed_at}`, with the target set as a first-class list rather than a note on the agent. RT04 (type and unit checker) enforces one unit basis across the members' constants; RT05 (semantic validator) refuses a single-target mechanism record for an agent whose polypharmacology record has more than one contributing member, and refuses a target set with no panel breadth, since the enumeration is otherwise unbounded; RT07 composes the per-target response functions and reports the attribution shares at the current exposure rather than a single potency; RT11 (monitor) carries a harm channel per contributing target, since they do not track one another (A21); RT09 (assurance kernel) reads the set when a co-administered agent blocks one member, and reports a reshaped rather than reduced expected response. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. Polypharmacology bears on P018 MechanismMatched, which requires the intervention's target and rationale to be linked explicitly: for a multi-target agent, a match on one member is a partial match, and the predicate should not be satisfied by naming the convenient target alone [S9, high]. It also bears on P007 ActionAdmissible through the per-target hazards, and on P017 ReassessmentRequired when an effect appears that the declared member cannot explain but another member can.

## 19. Executable check
`compose_effect(agent, exposure, blocked_targets)` returns the composite response and the per-target attribution shares. It refuses to return a single potency for a multi-target agent, returning the set of per-target parameters instead; refuses a target set with no declared panel breadth; refuses to treat the blockade of one member as a proportional reduction of the whole effect; refuses to attribute an observed effect to one member when the exposure engages others with non-zero contributions; and refuses to transport a target set measured in vitro to a patient without a free-concentration and expression declaration.

## 20. Falsifier
If selectively disabling every member of the recorded target set except the intended one left the agent's effect unchanged at therapeutic exposure, the polypharmacology claim adds nothing for that effect. If blocking one recorded member reduced the composite effect proportionally across all its components rather than removing one component, the additive composition in field 15 is wrong. At class level: if agents generally acted at one target at therapeutic exposure, the class would be an exception rather than the rule its own justification claims.

## 21. Competency questions
- Which targets does this agent engage at the exposure in use, and what does each contribute to the effect we are watching?
- If one of those targets is blocked, by disease or by another drug, how does the effect change in shape rather than in size?
- How broad was the screen behind this target set, and what would it take to say the set is complete?

## 22. Axiom bindings
- A01 Contextualized identity: the target set holds for one agent at a declared exposure range in a declared system.
- A16 Intervention rationale: the rationale must say which member of the set it relies on, or the intervention cannot be assessed.
- A21 Adverse response monitoring: each contributing target brings its own hazards, which do not track one another as the dose changes.
- A45 Reference contextuality: per-target constants and contributions are reported with the preparation and tissue in which they were obtained.
- A48 Causal role contextuality: a target's contribution is a causal claim relative to a declared model of the composite effect.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on adrenergic transmission, selectivity and adverse drug reactions (chapter and page to confirm).
- S2: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section describing combined alpha and beta adrenergic action, and warnings on organ perfusion (label version and revision date to confirm).
- S3: Anighoro A, Bajorath J and Rastelli G, 2014, Polypharmacology: challenges and opportunities in drug discovery, Journal of Medicinal Chemistry 57(19):7874 to 7887; multi-target action as the rule and the panel-bounded nature of target sets, details not re-extracted for this record.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter and beta-blockade as a confounder of the compensatory response (chapter and page not verified).
- S6: Baker JG, 2005, The selectivity of beta-adrenoceptor antagonists at the human beta1, beta2 and beta3 adrenoceptors, British Journal of Pharmacology 144(3):317 to 322; individual constants not independently re-verified for this record.
- S7: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter on multiple targets, exposure-dependent selectivity and mechanism-based toxicity (edition and page to confirm).
- S8: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S9: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: the definition reads as a property of the agent ("the action of a single agent on multiple targets") while the parent is Quality, so the bearer is unstated in the ontology; BCSOR:117 points at Administered agent BCSO:0574 because route and formulation decide reachable targets, but that leaves no bearer for a claim about a molecule independent of administration. Second finding: the definition requires contribution "to its therapeutic or adverse effects", which correctly excludes functionally silent promiscuous binding, but the release has no class for that excluded case, so a screening record of binding without function has nowhere to go. Third: the target set is bounded by the screening panel, and nothing in the release requires that bound to be stated, so an enumeration looks complete when it is a lower bound; the record adds `n_screened` as a required attribute for that reason. Fourth: the most decision-relevant consequence, that blocking one member reshapes rather than scales the effect, is carried only in fields 15 and 19; there is no relation expressing "contributes share w of the composite effect", so per-target weights live in attributes and are invisible to the graph. Wanted links: a weighted-contribution relation, which does not exist; BCSOR:033 BCSO:0552 Pharmacological specificity, Tier 2 in scope, but the wanted reading is "is the negation of", for which no relation family fits.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
