---
id: BCSO:0544
label: Mode of action
module: M20
parent: BCSO:0116
constraints: A01, A10, A14, A16, A39
predicates: none
links:
  - BCSOR:121 BCSO:0013 | modulates: a mode of action is stated as a change to a named function of the system
  - BCSOR:040 BCSO:0140 | justified by: a mode of action is what an intervention rationale rests on when the target-level mechanism is unknown
  - BCSOR:028 BCSO:0148 | manifests as: the functional change appears as an observed response
  - BCSOR:096 BCSO:0524 | decomposed by: a mechanism of action decomposes a mode of action once the target and the type of action on it are identified
  - BCSOR:126 BCSO:0114 | counteracts: a mode of action is chosen because the functional change it produces opposes the mechanism the maintained hypothesis names
  - BCSOR:112 BCSO:0438 | tested by: target engagement evidence tests whether a proposed target-level account of the mode is right
---
# BCSO:0544 Mode of action

## 1. Identity
ID BCSO:0544, label Mode of action, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0116 Mechanism.
Frozen definition: "The functional or system-level change produced by an agent, described without necessarily specifying its target-level mechanism."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A mechanism in the frozen sense, stated at the level of functions rather than of molecular entities: a causally organised account of how a functional change is produced, with the target-level steps left open. The frozen parent Mechanism BCSO:0116 fits, with the reservation that the definition's permission to omit the target-level account makes some instances closer to a described regularity than to a mechanism. [authoring judgment]

## 3. Scope and distinctions
An instance is a functional-level account for a named agent: "raises vascular tone and so mean arterial pressure", "reduces fibrinolysis and so blood loss", "lowers core temperature and reduces pain", "reduces gastric acidity". Paracetamol is the standard case of an agent in long clinical use whose mode of action is well described while its target-level mechanism remains contested [S1, high] [S2, moderate].
- Mechanism of action BCSO:0524: the target-level account, naming the target and the type of action on it. The relation between the two classes is decomposition: when the target is identified, the mechanism of action decomposes the mode. The commonest error in pharmacological writing is to use the two terms interchangeably, which loses exactly the epistemic difference this pair records (A10) [S3, high].
- Mechanism BCSO:0116: the genus, at any level.
- Intervention rationale BCSO:0140: the justification that cites a mode or a mechanism; the rationale is an information artifact about the decision, the mode is an account of the agent.
- Observed response BCSO:0148: what is measured; the mode is the account that explains it, and inferring a mode from a response alone is the causal-claim burden of A14.
- Expected response BCSO:0147: the prediction a mode licenses.
- Off-target effect BCSO:0527 and On-target effect (BCSO:0549, Tier 2): these are defined against the intended target, so they presuppose a mechanism of action; where only a mode is known, effects cannot be partitioned into on- and off-target at all, which is the practical cost of stopping at this level.

## 4. Necessary conditions
- A named agent and a named functional or system-level change. Remove either and nothing is described.
- A causal claim that the agent produces the change, with its evidential basis stated, since a mode without evidence is an association (A14) [S3, high].
- Independence from the target-level account: the mode must be statable without it. Remove that and the record is a mechanism of action, which is the stronger class.

## 5. Required attributes
- `agent_ref`, `function_ref` or `system_variable_ref`, `direction` and magnitude of change, `evidence_basis` and its type, `level` (functional, organ, system), `known_mechanism_of_action_ref` where one exists, `uncertainty` about the target-level account, `conditions` and `population`, `time` of assertion (A02).

## 6. Connections
- is_a BCSO:0116 Mechanism (frozen parent).
- modulates (BCSOR:121) BCSO:0013 Function: the object of a mode of action is a function, which is what makes the class functional-level rather than molecular.
- justified by (BCSOR:040) BCSO:0140 Intervention rationale: a mode of action is the pharmacological content of a rationale when no target-level account is available, and A16 requires the rationale to say which of the two it rests on.
- manifests as (BCSOR:028) BCSO:0148 Observed response: the functional change shows itself in measurement, and the mode is what licenses an expectation about which measurement will move.
- decomposed by (BCSOR:096) BCSO:0524 Mechanism of action: identifying the target and the type of action on it decomposes the functional account into target-level steps; the two classes are levels of one explanation, not rivals.
- counteracts (BCSOR:126) BCSO:0114 Mechanism hypothesis: a mode of action can be mechanistically matched to a diagnosed mechanism at the functional level, which is the weaker but often sufficient form of the match that P018 asks for.
- tested by (BCSOR:112) BCSO:0438 Target engagement: where a target-level account is proposed for a mode, engagement evidence is what tests it; where no target is proposed, this link is what the record is missing rather than what it has.
- Incoming: Mechanism of action BCSO:0524 specialises the explanation; Intervention BCSO:0133 and Dose or intensity BCSO:0141 are planned against it.

## 7. Domain profile bindings
Not warranted: external mechanism-of-action vocabularies attach to molecular targets and pathway classes, which is precisely the level this class is defined to leave open, so a code would assert more than the class states. [authoring judgment]

## 8. Physiological exemplar
Two modes of action carry the shared shock case, and the pair shows why the class earns its place. Noradrenaline's mode is "raises systemic vascular resistance and so mean arterial pressure, with some increase in cardiac output", and here the mechanism of action is also known, as alpha-1 and beta-1 adrenoceptor agonism, so the mode is fully decomposed [S1, high] [S4, high]. Paracetamol, given to the same patient for pain and fever, has the mode "reduces pain and lowers a raised core temperature" while its target-level mechanism remains contested after decades of use, with central cyclo-oxygenase inhibition, the AM404 metabolite and other accounts all in play [S2, moderate] [S5, moderate]. The clinical consequence of the difference is sharp: for noradrenaline the interactions and the adverse effects can be predicted from the target, and for paracetamol they cannot be, which is why its hepatotoxicity was characterised empirically and through its metabolite rather than from its mode [S1, high].

## 9. Failure and pathophysiology
Reasoning with modes fails in three ways. The first is the level confusion of calling a mode a mechanism, which licenses target-level inferences the evidence does not support: class effects, interaction predictions and off-target reasoning all require a target (A10) [S3, high]. The second is inferring a mode from an observed response, which is the association-to-causation step and needs controlled evidence, not consistency (A14, A15) [S3, high]. The third is premature closure: a plausible target-level story attached to a well-established mode becomes the textbook account and then resists revision, which is the history of several analgesics [S2, moderate] [S5, moderate]. Clinically, the cost of stopping at the mode is that effects cannot be partitioned into on- and off-target, so a new adverse effect has no mechanistic home and must be handled empirically.

## 10. Observables and measurement
Observable: the functional or system-level variable the mode names, measured in its own units, such as mean arterial pressure in mmHg, core temperature in degrees Celsius, or a clot lysis index. Procedure: controlled comparison with and without the agent, with the direction and magnitude of change estimated and confounding addressed; a mode is established at the level of a controlled effect estimate, not of a single observation [S3, high]. Limits: the measurement establishes that the change occurs, not how, so no measurement at this level can settle the target-level account, and a mode asserted from uncontrolled observation is a hypothesis (A14) [S3, high].

## 11. Temporal behaviour
The mode is an account and so does not itself have a time course, but it carries one: it licenses an expected latency and duration for the functional change, which is how a monitoring plan knows when to look. Noradrenaline's mode predicts a pressure change within a minute or two of a rate change, given its short plasma half-life of about 2 to 3 minutes, while an antipyretic mode predicts a temperature change over tens of minutes to hours [S4, moderate] [S1, high]. Modes are also revisable over the long term, as target-level work decomposes them; that epistemic time course belongs in field 25 and in the record's version history, not in the patient's chart [authoring judgment].

## 12. Clinical reasoning use
Question: what will this agent change about how the system works, and do we know how it does it? The first half supports planning and monitoring even without a target; the second half decides which further inferences are allowed, since class effects, interaction predictions and on- or off-target partitioning all need the target-level account [S3, high]. The error from ignoring the distinction is to make target-level predictions from functional-level knowledge; the error from over-weighting it is to withhold a useful agent because its mechanism is unknown, when the mode is well characterised and the evidence of effect is good (A39) [S1, high].

## 13. Intervention and pharmacological evidence
Paracetamol is recommended in multimodal analgesia and is in guideline use for pain and fever while its target-level mechanism remains contested, which is the clearest demonstration that an established mode of action plus outcome evidence is sufficient for clinical use [Evidence: guideline] [S6, moderate] [S2, moderate]. Tranexamic acid in trauma is the contrasting case, where the mode, reduced fibrinolysis and less bleeding, and the mechanism, blockade of plasminogen lysine binding sites, are both known, and the randomised mortality evidence attaches to the mode rather than to the mechanism [Evidence: RCT] [S7, moderate]. Guideline vasopressor practice is written in mode terms, as titration to a pressure target, with the mechanism available for interaction and adverse-effect reasoning [Evidence: guideline] [S8, high].

## 14. Non-biological realization
A behavioural-level description of what an intervention does to a model: "makes the model more cautious", "shortens its answers", "reduces refusals on benign prompts", stated without naming which parameters, features or layers carry the change. The transferable distinction is identical to the clinical one, since a behavioural account supports monitoring and rollback but not prediction of what else the same edit touched, which needs the parameter-level account. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A typed account at the function level: mode = {agent, function_or_variable, direction, effect_size with uncertainty, conditions, evidence_basis, mechanism_of_action_ref | null}. Formally it is an intervention claim on a system variable, E[Y | do(agent = a)] - E[Y | do(agent = 0)] = delta on the declared function, with no commitment to the path; the mechanism of action, when known, is a factorisation of that same effect through a named target node, so the mode is the marginal effect and the mechanism is the path decomposition. This makes the pair's relation precise: every mechanism of action implies a mode, and a mode constrains but does not determine the mechanism [S3, high] [authoring judgment].

## 16. Parameters and ranges
- effect size of the functional change the mode names | delta_F | agent- and function-specific; stated with its uncertainty and in the function's own units | units of the declared function variable | [S3, high]
- mean arterial pressure target that operationalises the vasopressor mode in the shared case | MAP_target | 65 | mmHg | [S8, high]
- noradrenaline plasma half-life, which sets the latency the mode licenses for a rate change | t_half_NA | about 2 to 3 | min | [S4, moderate]
- level at which the account is pitched, which decides what further inference is allowed | level | functional, organ or system; agent-specific | categorical | [authoring judgment]
- whether a target-level account exists for this mode, which gates on- and off-target partitioning | mechanism_known | boolean; false for paracetamol's analgesic mode as of this release | boolean | [S2, moderate]

## 17. Computational realization
A `ModeOfAction` record `{agent_ref, function_ref, direction, effect_size, uncertainty, level, evidence_basis, mechanism_of_action_ref, conditions, population, time}`, deliberately distinct from the `MechanismOfAction` record and linked to it when one exists. RT03 (ontology and profile resolver) resolves the function reference and refuses a mode whose object is a substance rather than a function; RT05 (semantic validator) refuses to answer a target-level query, such as an interaction or an on- versus off-target partition, from a mode alone, and refuses to upgrade a mode to a mechanism of action without a target and engagement evidence (A10); RT07 (plan composer) will plan and monitor from a mode, since monitoring needs only the function and its latency, but marks the plan as mechanism-unresolved; RT09 (assurance kernel) records the absence of a target-level account as a declared limitation of the rationale (A16); RT11 (monitor) watches the named function and attributes an unexplained effect to the gap rather than to an off-target action, because off-target is not definable here. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class is the weaker admissible input to P018 MechanismMatched: a functional-level match supports the mechanism-matched claim where no target-level account exists, and the predicate's evidence state should record which level the match was made at. It bears on P006 EvidenceSufficient, since a mode asserted from uncontrolled observation does not meet the bar, and on P016 SafeAbstentionRequired, where a target-level inference is being requested and only a mode is available [S9, high].

## 19. Executable check
`mode_of_action_valid(record)` and `answerable_from_mode(query)` operate on the record. The validator refuses a mode whose object is not a function or system variable; refuses one with no effect size or no evidence basis; refuses one that names a target, since that is a mechanism of action and belongs in the other record. `answerable_from_mode` refuses to answer, from a mode alone, any query about drug interactions at a shared target, class effects, on- versus off-target partitioning, or selectivity, and names the missing target-level account as the reason.

## 20. Falsifier
If, in a controlled comparison in the declared population, the agent produced no change in the named function in the stated direction, the mode is false. At class level: if every agent in clinical use had an established target-level mechanism, so that no account was ever stated at the functional level alone, the class would have no instances distinct from Mechanism of action BCSO:0524; paracetamol and several other long-used agents are the standing counterexample to that.

## 21. Competency questions
- What will this agent change about how the system works, and by how much?
- Is the target-level mechanism known, and therefore which further inferences, such as interactions or off-target effects, are available?
- Does the functional change the agent produces oppose the mechanism we have diagnosed?

## 22. Axiom bindings
- A01 Contextualized identity: the account holds for a named agent, function, population and conditions.
- A10 Mechanism/evidence distinction: the class exists to keep a functional account from being used as a target-level one.
- A14 Causal-claim burden: a mode asserts that the agent produces the change, which carries an evidential burden beyond consistency.
- A16 Intervention rationale: the rationale must state whether it rests on a mode or on a mechanism of action.
- A39 Model-error allowance: a mode without a target-level account is explicitly incomplete, and the record carries that incompleteness rather than hiding it.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, analgesics and antipyretics, and adrenergic agents (chapter and page to confirm); not verified online in this pass.
- S2: Graham GG, Davies MJ, Day RO, Mohamudally A and Scott KF, 2013, The modern pharmacology of paracetamol: therapeutic actions, mechanism of action, metabolism, toxicity and misuse, Inflammopharmacology 21(3):201 to 232; page range not independently verified.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter and the discussion of mechanism versus therapeutic effect (edition and page to confirm); not verified online in this pass.
- S4: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section (label version and revision date to confirm); not verified online in this pass.
- S5: Hogestatt ED et al., 2005, Conversion of acetaminophen to the bioactive N-acylphenolamine AM404 via fatty acid amide hydrolase-dependent arachidonic acid conjugation in the nervous system, Journal of Biological Chemistry 280(36):31405 to 31412; page range not independently verified.
- S6: Chou R et al., 2016, Management of postoperative pain: a clinical practice guideline, Journal of Pain 17(2):131 to 157; recommendation on multimodal analgesia summarised from knowledge, not re-read in this pass.
- S7: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32; effect sizes summarised from knowledge, not re-read in this pass.
- S8: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P006, P016 and P018.

## 24. Known gaps and limitations
Release finding: Mode of action and Mechanism of action BCSO:0524 share the frozen parent BCSO:0116 Mechanism and are therefore siblings, although the relation between them is one of levels: a mechanism of action decomposes a mode, and every mechanism of action implies one. The record carries this with BCSOR:096 decomposed by, but a sibling pair understates it, and a later release should consider making Mechanism of action a subclass of Mode of action or declaring an explicit level axis. Second finding: the definition's "without necessarily specifying" makes the class satisfiable by a record that does specify the target, so every mechanism of action also satisfies this definition and the two classes are not disjoint; the record treats the class as the level at which the account is pitched, and the definition should say "described at the functional level, whether or not a target-level mechanism is known". Third finding: because on- and off-target effects are defined against an intended target, an agent known only at the mode level cannot have its effects partitioned, so three classes in this module silently depend on a mechanism of action being available; nothing in the release records that dependency. Wanted link: BCSOR:065 BCSO:0549 On-target effect, Tier 2, to record the dependency just named, better asserted from that record's side.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
