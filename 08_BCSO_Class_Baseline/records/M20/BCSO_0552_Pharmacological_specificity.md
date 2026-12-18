---
id: BCSO:0552
label: Pharmacological specificity
module: M20
parent: Quality
constraints: A01, A34, A45, A48
predicates: none
links:
  - BCSOR:117 BCSO:0574 | quality of: specificity is borne by an administered agent, relative to a declared mechanism
  - BCSOR:097 BCSO:0531 | coupled to: specificity and selectivity move together but answer different questions
  - BCSOR:018 BCSO:0554 | constrained by: multi-target action bounds how specific an agent's effects can be
  - BCSOR:025 BCSO:0152 | contributes to: a more specific agent widens the window in which its effects can be attributed to one mechanism
  - BCSOR:102 BCSO:0524 | indicator of: high specificity is what makes an effect readable as evidence about a single declared mechanism
---
# BCSO:0552 Pharmacological specificity

## 1. Identity
ID BCSO:0552, label Pharmacological specificity, module M20 Pharmacodynamics & Modulation, frozen parent Quality.
Frozen definition: "The extent to which an agent's effects arise from a single target or mechanism, as distinct from selectivity across targets; not diagnostic specificity."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A quality of an agent relative to a declared mechanism and a declared concentration range. It is not a property of a molecule in the abstract: the same agent is specific at one exposure and not at another, which is the property it shares with selectivity and the reason both are concentration-indexed. [authoring judgment]

## 3. Scope and distinctions
An instance is a statement about one agent and one mechanism: "at the exposures used clinically, the effects of this agent arise from beta-1 adrenoceptor blockade" is a specificity claim; "this agent binds beta-1 one hundredfold more tightly than beta-2" is a selectivity claim. The two can diverge in both directions.
- Selectivity BCSO:0531: a ratio across targets, measured as affinities or potencies. An agent can be highly selective and still produce effects through more than one mechanism, for instance when its single target sits in several pathways; and an agent with modest selectivity can be effectively specific if the second target is not expressed where the agent reaches. The release's own gloss, "acts only here" versus "acts here first", is the right summary.
- Polypharmacology BCSO:0554: multi-target action as a property of the agent. It is the direct negation of specificity in the usual case, and the two classes should be read as a pair.
- Diagnostic specificity BCSO:0375: the probability that a test is negative in the absence of the condition. The frozen definition explicitly excludes it, and the shared word is the commonest source of confusion in records that mix pharmacology and test performance.
- On-target effect BCSO:0549 and Off-target effect BCSO:0527: the realized consequences. Low specificity predicts off-target effects, but an agent can be perfectly specific and still cause harm, through the mechanism itself.
- Mechanism of action BCSO:0524: what specificity is specificity about. With no declared mechanism, the claim has no content, which is why the BCSOR:102 link runs there.
- Mode of action BCSO:0544: a system-level description with no target named. A specificity claim stated at mode level is weaker and should be graded accordingly.

## 4. Necessary conditions
- A declared mechanism, single or candidate, against which "arise from" can be evaluated (A48: a causal role is contextual to a declared model).
- A declared exposure range, since the claim fails at high enough concentration for essentially every agent.
- Evidence of the negative kind: effects attributable to other mechanisms were looked for and not found, or were bounded. A specificity claim with no search behind it is an assumption.
- A declared system or population, since expression of alternative targets differs between tissues and between patients (A45).

## 5. Required attributes
- `agent_ref`, `declared_mechanism_ref`, `exposure_range` over which the claim holds, `alternative_mechanisms_assessed` with the evidence for each, `fraction_of_effect_attributed` where quantified, `system_ref`, `evidence_kind`, `confidence`, `time` or version of the assessment.

## 6. Connections
- is_a Quality (upper level, not one of the 300).
- quality of (BCSOR:117) BCSO:0574 Administered agent: the bearer is the agent as administered, since formulation and route affect which tissues it reaches and therefore which mechanisms it can engage.
- coupled to (BCSOR:097) BCSO:0531 Selectivity: the two qualities constrain each other but answer different questions, and a record that reports only one invites the wrong inference.
- constrained by (BCSOR:018) BCSO:0554 Polypharmacology: where an agent is known to act at several targets, the specificity claim must be bounded by what each contributes.
- contributes to (BCSOR:025) BCSO:0152 Therapeutic window: specificity widens the range in which an observed effect can be attributed to the intended mechanism, which is an interpretive window as much as a therapeutic one.
- indicator of (BCSOR:102) BCSO:0524 Mechanism of action: an effect produced by a highly specific agent is readable as evidence about that mechanism, which is the basis of using such agents as pharmacological probes.
- Incoming: Selectivity BCSO:0531 records it as a wanted link; Off-target effect BCSO:0527 and On-target effect BCSO:0549 are its realized consequences; Diagnostic specificity BCSO:0375 is its homonym and must be kept apart.

## 7. Domain profile bindings
Not warranted: no clinical or regulatory vocabulary carries a code for the fraction of an agent's effects attributable to one mechanism, and the word "specificity" in measurement vocabularies denotes the diagnostic quantity this class is defined against. [authoring judgment]

## 8. Physiological exemplar
Metoprolol in a bleeding patient. The clinically relevant claim is not that metoprolol binds beta-1 more tightly than beta-2, which is a selectivity statement, but that at the doses in use the effects seen in this patient arise from beta-1 blockade: the blunted heart-rate response to a 15 to 30 percent blood volume loss, the maintained vasoconstriction, the normal pulse pressure narrowing [S1, high] [S2, high]. That claim is defeasible at higher exposure, where beta-2 effects appear, and it is the reason cardioselective beta-blockers are called cardioselective rather than cardiospecific [S1, high] [S3, moderate]. Noradrenaline is the contrasting case: it is not specific in this sense, since its clinical effect arises from alpha-1, beta-1 and to a lesser extent beta-2 adrenoceptor engagement together, and its vasopressor action in septic shock cannot be attributed to a single mechanism even at the titrated dose that reaches a mean arterial pressure of 65 mmHg [S4, moderate] [S5, high].

## 9. Failure and pathophysiology
Specificity claims fail quietly. They fail with dose, because every agent engages additional mechanisms somewhere above its therapeutic range, and the record that asserted specificity usually does not carry the range at which it was checked [S6, high]. They fail with the patient, since an alternative target not expressed in the study population may be expressed in this one, which is the structural reason specificity is a claim about a system and not about a molecule [S6, high]. They fail with knowledge, since a mechanism not yet characterised cannot be excluded, and the fraction of an agent's effect attributed to its declared mechanism tends to fall as a target is studied [S7, moderate]. The reasoning failure that follows is probe misuse: treating a specific agent's effect as a clean read-out of one mechanism, and drawing a mechanistic conclusion that the agent cannot support [S7, moderate].

## 10. Observables and measurement
Specificity is assessed rather than measured. The strongest evidence is convergent: the effect is abolished by an independent means of disabling the declared mechanism, reproduced by a structurally unrelated agent with the same declared mechanism, and absent in a system lacking the target [S7, moderate] [S6, high]. Where quantified, it is reported as the fraction of the observed effect attributable to the declared mechanism, dimensionless and bounded 0 to 1, with the exposure at which it was measured [authoring judgment]. Selectivity ratios, which are measurable, are a lower bound on specificity rather than a substitute for it [S8, high]. Limits: no experiment establishes specificity positively; it is always an upper bound given what was looked for, and the record must list what was assessed (field 5) [S7, moderate].

## 11. Temporal behaviour
As a quality it has no duration, but its warrant has a version: a specificity claim is relative to the state of knowledge and to the exposure history, so a claim made at a therapeutic dose does not hold during accumulation or overdose, and one made before a second target was characterised does not survive its characterisation [S7, moderate] [S6, high]. For agents whose metabolites are active, specificity must also be asserted over the parent and the metabolite together, so it has the time structure of exposure rather than of a single dose [S6, high].

## 12. Clinical reasoning use
Question: can what I am seeing be attributed to the mechanism I intended, or could another mechanism of this agent explain it? The answer decides whether an observation is evidence about a mechanism at all. Ignoring the class produces two errors: using a non-specific agent's effect as a mechanistic argument, which is the pharmacological probe fallacy, and attributing an adverse effect to the declared mechanism because that is the one in the record [S7, moderate] [S6, high]. In shock the practical form is that a response to noradrenaline tells you the adrenergic system can still produce vasoconstriction; it does not tell you which receptor population or pathway is responsible, and a record that implies otherwise is overreaching [S4, moderate].

## 13. Intervention and pharmacological evidence
Guidance for the use of chemical probes in biology sets explicit criteria for when an agent's effect may be read as evidence about one target, including potency, selectivity and the use of an inactive control and a second chemotype; those criteria are the operational definition of a specificity claim [Evidence: expert consensus] [S7, moderate]. Label-level statements that cardioselectivity is relative and is lost at higher doses are the clinical expression of the same limit [Evidence: guideline] [S3, moderate]. The general claim that specificity cannot be demonstrated positively, only bounded by the alternatives assessed, is epistemic rather than empirical and is marked as such [Evidence: mechanistic] [S6, high].

## 14. Non-biological realization
Whether an intervention touches only one mechanism at any intensity: an edit that is clean at a small norm and spills into unrelated features at a larger one has the same structure as an agent that is specific at therapeutic exposure and not in overdose. The engineering counterpart of the probe criteria is a second, unrelated intervention with the same intended effect and a control intervention with none; agreement across them is what licenses a mechanistic claim. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Let the observed effect decompose over mechanisms m as E_obs(C) = sum_m E_m(C), where each E_m is that mechanism's own concentration-response contribution. Specificity relative to a declared mechanism m0 at concentration C is S_spec(C) = E_m0(C)/E_obs(C), bounded 0 to 1 and falling as C rises whenever any other mechanism has a higher EC50 but a non-zero E_max. Its lower bound from affinity data alone is set by the selectivity ratio: with one alternative target of dissociation constant K2 against the declared target's K_D, the alternative's occupancy ratio approaches 1 as C rises far above both constants, which is why no agent is specific at unbounded exposure. The epistemic form matters as much as the quantitative one: S_spec is an upper bound given the mechanisms enumerated, so the record must carry the enumeration, not just the number [S8, high] [S7, moderate].

## 16. Parameters and ranges
- fraction of the observed effect attributable to the declared mechanism | S_spec | 0 to 1, falling as exposure rises | dimensionless | [authoring judgment]
- dissociation constant at the declared target | K_D | per agent-target pair, in concentration units | mol/L | [S8, high]
- dissociation constant at the nearest alternative target | K_B | per agent-target pair | mol/L | [S8, high]
- selectivity ratio giving the lower bound of specificity from affinity alone | S | K_B/K_D | dimensionless | [S8, high]
- number of alternative mechanisms explicitly assessed and bounded | n_assessed | per claim; a claim with 0 is an assumption, not a finding | count | [S7, moderate]
- blood loss at which the beta-1 specificity claim does its clinical work in the shared case | L_classII | 15 to 30 | percent of blood volume | [S2, high]
- mean arterial pressure target at which noradrenaline's multi-mechanism action is titrated, illustrating a low-specificity agent | MAP_target | 65 | mmHg | [S5, high]

## 17. Computational realization
A `Specificity` assessment record `{agent_ref, declared_mechanism_ref, exposure_range, alternatives_assessed[{mechanism_ref, evidence, bound}], S_spec, system_ref, evidence_kind, confidence, assessed_at}`, written as a dated assessment rather than as a fixed attribute of the agent. RT05 (semantic validator) refuses a specificity claim with no declared mechanism, no exposure range or an empty alternatives list, since each of those turns the claim into an assumption; RT06 (evidence weighing) downgrades any mechanistic inference drawn from an agent whose specificity record is absent or whose claim does not cover the exposure in use; RT03 versions the assessment, so that characterising a new target invalidates the earlier claim rather than silently coexisting with it (A33-adjacent); RT11 (monitor) raises the specificity question when an observed effect is not predicted by the declared mechanism, rather than attributing it there by default. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. Specificity is an evidence-quality input to P006 EvidenceSufficient and to P018 MechanismMatched: an effect offered as evidence that a mechanism is operating is only as good as the specificity of the agent that produced it, so a mechanism match supported by a non-specific probe should not clear the predicate on that evidence alone [S9, high]. It also bears on P015 NoSilentSemanticLoss, since carrying a specificity claim into another context without its exposure range and its enumeration of alternatives drops the conditions that made it true.

## 19. Executable check
`specificity_claim(agent, mechanism, exposure, alternatives)` returns the bound and the warrant. It refuses a claim with no enumerated alternatives, returning "assumption, not assessed"; refuses to apply a claim outside the exposure range in which it was assessed; refuses to equate a selectivity ratio with specificity, reporting it as a lower bound instead; refuses to treat this class as diagnostic specificity, which is a different quantity with a different unit basis; and refuses to let a mechanistic conclusion stand on a single agent with no independent means of disabling the mechanism.

## 20. Falsifier
If an effect attributed to an agent's declared mechanism persisted when that mechanism was independently disabled, at the same exposure and in the same system, the specificity claim is false. Equally, if the effect were absent with a structurally unrelated agent acting at the same declared target, the attribution is unsupported. At class level: if specificity could be established positively by a single experiment, the enumeration requirement this record imposes would be unnecessary, and the class's epistemic character would be wrong.

## 21. Competency questions
- Can this observed effect be attributed to the mechanism we declared, and what alternatives were ruled out?
- Over what exposure range does the specificity claim hold, and is the current exposure inside it?
- Is this agent usable as evidence about a mechanism, or only as a treatment?

## 22. Axiom bindings
- A01 Contextualized identity: a specificity claim holds for one agent, mechanism, exposure range and system.
- A34 Semantic determinacy: the attributed fraction has a declared domain of 0 to 1 and must not be confused with the diagnostic quantity of the same name.
- A45 Reference contextuality: the claim inherits the population and preparation in which the alternatives were assessed.
- A48 Causal role contextuality: "arise from a single mechanism" is a causal claim relative to a declared model, and the model must be named.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on selectivity, adrenergic transmission and beta-adrenoceptor antagonists (chapter and page to confirm).
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter and confounders of the heart-rate response (chapter and page not verified).
- S3: Metoprolol tartrate tablets, US prescribing information, DailyMed, National Library of Medicine; statements on relative cardioselectivity and its loss at higher doses (label version and revision date to confirm).
- S4: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section describing alpha and beta adrenergic action (label version and revision date to confirm).
- S5: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S6: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter on selectivity, specificity and dose-dependent loss of both (edition and page to confirm).
- S7: Blagg J and Workman P, 2017, Choose and use your chemical probe wisely to explore cancer biology, Cancer Cell 32(1):9 to 25; criteria for reading an agent's effect as evidence about one target, details not re-extracted for this record.
- S8: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S9: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P006, P015 and P018.

## 24. Known gaps and limitations
Release finding: the definition contrasts specificity with selectivity and with diagnostic specificity but does not say what makes a specificity claim true, and the honest answer is that it is an upper bound relative to the alternatives assessed rather than a measurable quantity. The record therefore makes the enumeration of assessed alternatives a required attribute, which the definition does not demand, and a reader who treats S_spec as a measured fraction will overstate it. Second finding: the parent is the upper-level Quality, so nothing states the bearer; BCSOR:117 points at Administered agent BCSO:0574 rather than at a substance class, which is deliberate, since route and formulation change which mechanisms are reachable, but it means a specificity claim about a molecule in the abstract has no bearer in this release. Third: the homonym with Diagnostic specificity BCSO:0375 is handled by a note in the definition only; the two classes share a label stem in different modules and nothing prevents a profile from binding the wrong one. Fourth: the class is defined over mechanisms while Selectivity BCSO:0531 is defined over targets, and the release has no relation expressing "same target, several mechanisms", which is the case that separates them most sharply. Wanted links: BCSOR:033 BCSO:0375 Diagnostic specificity as an explicit homonym separation, for which no relation family fits; BCSOR:018 BCSO:0569 Probe dependence, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
