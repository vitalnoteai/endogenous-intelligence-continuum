---
id: BCSO:0524
label: Mechanism of action
module: M20
parent: BCSO:0116
constraints: A10, A14, A16, A31
predicates: none
links:
  - BCSOR:001 BCSO:0529 | has part: the named pharmacological target is a constituent of the mechanism
  - BCSOR:001 BCSO:0519 | has part: binding at the target is the mechanism's first step
  - BCSOR:026 BCSO:0636 | mediated by: signal transduction carries the action from the target onward
  - BCSOR:112 BCSO:0438 | tested by: target engagement evidence tests the mechanism's first link
  - BCSOR:040 BCSO:0140 | justified by: a mechanism of action is the pharmacological content of an intervention rationale
  - BCSOR:126 BCSO:0114 | counteracts: a mechanism of action is chosen because it opposes the mechanism the maintained hypothesis names
---
# BCSO:0524 Mechanism of action

## 1. Identity
ID BCSO:0524, label Mechanism of action, module M20 Pharmacodynamics & Modulation, RC-3.0 parent BCSO:0116 Mechanism.
RC-3.0 definition: "The specific target-level interaction through which an agent produces its effect, naming the target and the type of action on it."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A mechanism, in the frozen sense of a causally organized set of entities and activities through which a phenomenon is produced, restricted to the target level and to an agent's effect. Parent Mechanism BCSO:0116 fits. An asserted mechanism of action is also an information content entity when it appears in a label or a record, and the record keeps the assertion and the mechanism apart (A10). [authoring judgment]

## 3. Scope and distinctions
An instance names a target and an action type: "alpha-1 adrenoceptor agonism", "beta-1 adrenoceptor competitive antagonism", "irreversible cyclooxygenase-1 acetylation", "sodium-potassium ATPase inhibition".
- Mode of action (BCSO:0544, Tier 2): the system-level change without the target-level claim ("raises vascular tone"). The pair exists so that an agent whose molecular target is unknown can still be reasoned about; collapsing the two is the usual source of hand-waving mechanism claims [S1, high].
- Pharmacological target BCSO:0529: one constituent, the entity. The mechanism adds the action type and the downstream link.
- Mechanism hypothesis BCSO:0114: the epistemic object, a candidate mechanism being maintained and tested. A labelled mechanism of action is often itself only well-supported hypothesis, and the record should say which.
- Intervention rationale BCSO:0140: the justification given for an action; a mechanism of action is its pharmacological content, plus evidence and a decision threshold.
- Polypharmacology (BCSO:0554, Tier 2): one agent with several mechanisms of action, which is the rule rather than the exception.

## 4. Necessary conditions
- A named target (A16 requires the target to be referenced, and this class is where that reference is made specific).
- A named action type on that target: agonism, antagonism, inhibition, activation, allosteric modulation, substrate competition, covalent inactivation, sequestration.
- A declared causal path from that interaction to the effect claimed, at least in outline (A14).
- Declared validity limits: concentration range, tissue, species, and what the mechanism does not explain (A31).

## 5. Required attributes
- `agent_ref`, `target_ref` (BCSO:0529), `action_type`, `pathway_ref` (BCSO:0636 or named downstream steps), `effect_claimed`, `evidence_refs[]` with grade, `epistemic_status` (established, probable, hypothesis), `concentration_range_of_validity`, `other_mechanisms[]` for the same agent.

## 6. Connections
- is_a BCSO:0116 Mechanism (release parent).
- has part (BCSOR:001) BCSO:0529 Pharmacological target: the entity acted on.
- has part (BCSOR:001) BCSO:0519 Binding: for ligand-based mechanisms, the association is the first activity in the chain.
- mediated by (BCSOR:026) BCSO:0636 Signal transduction: the step that carries the target-level interaction into a cell or system state change.
- tested by (BCSOR:112) BCSO:0438 Target engagement: engagement evidence tests the first link without testing the rest.
- justified by (BCSOR:040) BCSO:0140 Intervention rationale: the rationale is where a mechanism is cited to support an action, with its evidence and threshold.
- counteracts (BCSOR:126) BCSO:0114 Mechanism hypothesis: noradrenaline's alpha-1 agonism (raises vascular tone) counteracts the maintained hypothesis of vasoplegia (loss of vascular tone). This is the link P018 MechanismMatched reads: the treatment answers the diagnosis. It asserts the rationale, not that the effect was achieved. Added at the Tier 1 gate.
- Incoming: Agonist BCSO:0517, Antagonist BCSO:0518 and Modulator BCSO:0526 are classified by the action type this class names; Off-target effect BCSO:0527 arises from a second, unintended mechanism of the same agent.

## 7. Domain profile bindings
A clean external match exists at the agent-class level: a pharmacology domain profile may bind `action_type` plus `target_ref` to an FDA Established Pharmacologic Class mechanism-of-action term (for example "alpha-1 Adrenergic Agonist") and to the structured product label's mechanism-of-action section [S2, moderate]. Those codes name a class of agents, not an instance of the mechanism in a patient, so the binding is at class level only. [authoring judgment]

## 8. Physiological exemplar
Noradrenaline in shock, written out: agonism at alpha-1 adrenoceptors on vascular smooth muscle, Gq coupling, phospholipase C activation, rising intracellular calcium, myosin light-chain phosphorylation, vasoconstriction, rising systemic vascular resistance and mean arterial pressure; with a parallel mechanism at cardiac beta-1 adrenoceptors through Gs, cyclic AMP and protein kinase A, giving modest inotropy and chronotropy [S1, high] [S3, moderate]. The beta-blocked patient shows what naming the mechanism buys: blockade at beta-1 subtracts the second chain while leaving the first intact, which predicts the observed pattern of preserved vasoconstriction with a blunted heart-rate response [S1, high] [S4, high].

## 9. Failure and pathophysiology
Mechanism claims fail in three ways. They are incomplete: the named target is real, but a second target contributes much of the effect, so predictions from the single mechanism fail at higher doses (polypharmacology). They are misattributed: a drug class effect is assigned to the mechanism when it arises from a metabolite, from a physicochemical property, or from an off-target action. They are unfalsifiable as stated: "modulates the sympathetic system" names no target and no action type, so no observation can test it [S1, high] [S5, moderate]. The clinical consequence of a wrong mechanism is a wrong failure attribution: dose escalation when the pathway is blocked downstream, or abandonment of a mechanism that was never engaged.

## 10. Observables and measurement
A mechanism is not observed; its links are tested one at a time. Binding and occupancy test the first link; a selective antagonist abolishing the effect tests target dependence; genetic removal of the target tests necessity; pathway biomarkers (cyclic AMP, calcium transients, downstream phosphorylation) test the transduction step; and the effect itself is the last link [S1, high] [S5, moderate]. Units are those of each assay, and the mechanism record carries which links have been tested and which are inferred [authoring judgment].

## 11. Temporal behaviour
The chain has a latency, which is the sum of its steps: milliseconds to seconds for ion-channel mechanisms, tens of seconds to minutes for G-protein-coupled vasoconstriction, hours to days for transcriptional mechanisms, and, for irreversible mechanisms, an offset governed by target resynthesis rather than by clearance [S1, high]. A mechanism claim that is silent about latency cannot be used to judge whether an observed response arrived in its expected window, which is what P017 ReassessmentRequired asks [S6, high].

## 12. Clinical reasoning use
Question: by what route does this agent produce what it produces, and what does that route predict beyond the intended effect? The answer gives class-level prediction (another alpha-1 agonist should behave similarly), interaction prediction (two agents at the same target compete), and translation (which parts of the mechanism are species- or tissue-specific). The error from ignoring the class is reasoning from drug names and trial results alone, which cannot anticipate an interaction or explain a failure [S5, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
A mechanism-targeted intervention must reference target, rationale, expected response and monitoring criterion, so a named mechanism of action is a governance requirement and not a scientific ornament [Evidence: expert consensus] [S6, high]. Where mechanism is known, class-level substitution is defensible: the guideline preference for noradrenaline over dopamine in septic shock rests partly on mechanism (dopamine's broader receptor profile at higher doses) alongside trial evidence of more arrhythmia with dopamine [Evidence: guideline] [S7, high] [Evidence: RCT] [S8, moderate].

## 14. Non-biological realization
The exact parameter or circuit interaction through which an intervention works: "down-weights the attention head that copies the prior turn's refusal", as against "makes the model more compliant". The first names a locus and an operation and can be tested by ablating it; the second cannot. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A mechanism of action is a directed causal chain M = (T, a, S, f) with target T, action type a, intermediate steps S = (s1 ... sn) and a composed transfer f = f_n ∘ ... ∘ f_1 mapping occupancy to effect, so E = f(f_occ([A], KA)) with the operational model as the simplest non-trivial instance, E = Emax·tau·[A]/(KA + [A](1 + tau)). Action type fixes the sign and form of f_1: agonism gives positive tau, neutral antagonism tau = 0 with a competitive term in f_occ, inverse agonism negative tau, non-competitive inhibition a multiplicative reduction of Emax [S9, high] [S10, high].

## 16. Parameters and ranges
- agonist dissociation constant for the named target | K_A | per agent-target pair, in concentration units | mol/L | [S9, high]
- efficacy parameter fixing the action type's sign and strength | tau | positive for agonism, 0 for neutral antagonism, negative for inverse agonism | dimensionless | [S9, high]
- antagonist dissociation constant where the action type is competitive antagonism | K_B | per agent-target pair | mol/L | [S10, high]
- latency of the named chain from exposure change to effect | t_lat | seconds for channel mechanisms; 1 to 5 min for catecholamine vasoconstriction at the bedside; hours for transcriptional | min | [S3, moderate]
- number of chain links with direct evidence in this record | n_tested | per record; a mechanism with n_tested = 0 is an hypothesis | count | [authoring judgment]

## 17. Computational realization
A `MechanismOfAction` record `{agent_ref, target_ref, action_type, pathway_steps[], effect_claimed, evidence_refs[], epistemic_status, validity_range, latency}`, linked to the intervention's rationale rather than stored in free text. RT03 (ontology and profile resolver) resolves the target and action type against the profile's controlled vocabulary; RT05 (semantic validator) refuses a mechanism with no target or no action type and refuses to label an untested chain "established"; RT07 (reasoning engine) maintains it as one of the competing mechanism hypotheses rather than collapsing it to a fact (A10, A11-adjacent); RT08 (planner) requires it before proposing a mechanism-targeted action; RT09 (assurance kernel) evaluates P018 MechanismMatched against it. [authoring judgment]

## 18. Predicate roles
No release predicate names this class, but it is the object P018 MechanismMatched tests: the text inherited from RC-2.2 requires the intervention target and rationale to be linked to a maintained mechanism or policy relation whose evidence and decision threshold satisfy the profile, and states that proxy improvement alone is insufficient [S6, high]. P017 ReassessmentRequired uses the mechanism's declared latency to decide whether a response fell outside its expected temporal window.

## 19. Executable check
`mechanism_valid(record)` requires a resolvable target, an action type from the controlled list, at least one declared downstream step, an effect claim and an epistemic status. It refuses a mechanism whose target is a syndrome or a physiological variable rather than a molecular entity; refuses an action type of "modulates" with no direction or parameter named, since the Modulation class requires gain, sensitivity, threshold, plasticity or set point to be specified; refuses "established" status with no evidence reference; and refuses to let P018 pass on a mechanism whose only support is an improved proxy.

## 20. Falsifier
If the effect survived removal of the named target or complete blockade of the named action type, the mechanism as stated is not the route. If a selective agent with the same action type at the same target failed to reproduce the effect in the same system, the mechanism does not explain it. For an irreversible mechanism, if the effect's offset tracked clearance rather than target resynthesis, the action type is wrong.

## 21. Competency questions
- Through which target and action type does this agent produce its effect, and which links of that chain have been tested?
- What else does this mechanism predict, in benefit, harm and interaction?
- If the response is absent, does the mechanism tell us whether to raise exposure, change agent, or change hypothesis?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the mechanism is represented separately from the evidence cited for it.
- A14 Causal-claim burden: the chain from target interaction to effect names the model under which it is claimed to hold.
- A16 Intervention rationale: the mechanism supplies the target and rationale an intervention must reference.
- A31 Boundary-condition obligation: the record declares the concentration, tissue and species limits within which the mechanism is claimed.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, receptor signalling and adrenergic transmission (chapter and page to confirm).
- S2: US Food and Drug Administration, Established Pharmacologic Class (EPC) text phrases and structured product labelling mechanism-of-action sections, as published through DailyMed; individual class phrases not re-verified here.
- S3: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section (label version and revision date to confirm).
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; shock chapter, blunted heart-rate response under beta-blockade (chapter and page not verified).
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter (edition and page to confirm).
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P017 and P018, and A_constraints_v3.0.csv, A16.
- S7: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S8: De Backer D et al., 2010, Comparison of dopamine and norepinephrine in the treatment of shock, New England Journal of Medicine 362(9):779 to 789.
- S9: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S10: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58.

## 24. Known gaps and limitations
Release finding: the definition requires the mechanism to name "the target and the type of action on it", but the release provides no controlled vocabulary of action types, so each profile will invent its own; a later release should enumerate them, since the action type is what fixes the sign and form of the response model. A second finding: the parent Mechanism BCSO:0116 is about how a phenomenon is produced in general, while this class is agent-relative, so an agent with several mechanisms produces several instances for one effect, and the release gives no rule for apportioning an effect among them. Polypharmacology BCSO:0554, which names that situation, is Tier 2. Wanted links: BCSOR:065 BCSO:0544 Mode of action, Tier 2; BCSOR:117 BCSO:0554 Polypharmacology, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
