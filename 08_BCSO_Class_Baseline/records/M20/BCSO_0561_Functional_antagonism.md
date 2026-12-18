---
id: BCSO:0561
label: Functional antagonism
module: M20
parent: BCSO:0551
constraints: A01, A09, A14, A53
predicates: none
links:
  - BCSOR:026 BCSO:0636 | mediated by: the opposition is carried by shared downstream signal transduction rather than by a shared site
  - BCSOR:026 BCSO:0328 | mediated by: in the target-loss form, agonist-induced desensitization and internalisation are the mechanism of the block
  - BCSOR:111 BCSO:0638 | inhibits: it impedes the signalling process the agonist would otherwise sustain
  - BCSOR:043 BCSO:0517 | interacts with: the relation is defined against a named agonist whose response is reduced
  - BCSOR:126 BCSO:0524 | counteracts: it is chosen to oppose a named mechanism of action without competing for its site
---
# BCSO:0561 Functional antagonism

## 1. Identity
ID BCSO:0561, label Functional antagonism, module M20 Pharmacodynamics & Modulation, release parent BCSO:0551 Pharmacological antagonism.
Release definition (RC-3.0 draft, Tier 3): "Reduction of an agonist's response by an agent acting on another target in the same cell or system that opposes it through shared downstream signalling, or by agonist-induced target loss."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A relation between two agents' effects, realised in a convergence point downstream of two distinct binding events, or in the loss of a target population. It inherits from Pharmacological antagonism BCSO:0551. The definition joins two mechanisms under one label, which the record keeps separate throughout (see field 24). [authoring judgment]

## 3. Scope and distinctions
Two forms, both instances of the class.
Convergence form: an instance is two agents at two targets in one cell whose signals meet with opposite sign, for example a Gs-coupled beta-2 agonist relaxing airway smooth muscle against a Gq-coupled contractile agonist in the same cell, where the opposition is in cytosolic calcium and myosin light-chain phosphorylation [S1, high] [S2, high].
Target-loss form: an instance is an agonist that, by sustained activation, drives internalisation and degradation of its own receptor so that the net effect on the pathway is blockade, as with sphingosine-1-phosphate receptor modulators, conventionally called functional antagonists for this reason [S3, moderate].
- Competitive antagonism BCSO:0537 and Non-competitive antagonism BCSO:0546: a shared target. Here there is none.
- Physiological antagonism BCSO:0553: opposition between two systems or tissues, for example a pressor against a vasodilator acting on different cells. The separating test is locality: if the two signals converge inside one cell, it is functional antagonism; if they oppose only at the level of the organ or the regulated variable, it is physiological. The boundary is thin, and this record draws it by hand.
- Chemical antagonism BCSO:0559: the two agents combine; no signalling is involved.
- Desensitization BCSO:0328: the process that carries the target-loss form. Functional antagonism is the resulting relation between an agent and an agonist response, not the regulatory process itself.
- Inverse agonist BCSO:0541 and Neutral antagonist BCSO:0568: these reduce response at the target. A functional antagonist leaves the target's own responsiveness untouched in the convergence form.

## 4. Necessary conditions
- Two distinct targets, or one target removed rather than occupied. Remove this and the relation is orthosteric or allosteric.
- A shared downstream node with opposite sign, in the convergence form, inside one cell or one tightly coupled system (A53).
- Sustained activation sufficient for target loss, in the target-loss form, so that the net direction of effect is blockade rather than activation.
- A declared causal model, since the claim is that the opposition runs through a named node and not merely that the two effects differ (A14).

## 5. Required attributes
- `antagonising_agent_ref`, `agonist_ref`, `agonist_target_ref`, `antagonist_target_ref`, `convergence_node` or `loss_mechanism`, `cell_or_system_ref`, `response_measure`, `form` (convergence or target loss), `surmountability`, `time_to_effect`, `source_ref`.

## 6. Connections
- is_a BCSO:0551 Pharmacological antagonism (release parent).
- mediated by (BCSOR:026) BCSO:0636 Signal transduction: in the convergence form the opposition is carried entirely by downstream transduction, which is what distinguishes it from site-level antagonism.
- mediated by (BCSOR:026) BCSO:0328 Desensitization: in the target-loss form the mechanism is agonist-driven loss of functional target, so the class borrows a regulatory process as its mechanism.
- inhibits (BCSOR:111) BCSO:0638 Signalling process: the impeded object is the agonist's signalling, not its binding.
- interacts with (BCSOR:043) BCSO:0517 Agonist: the relation exists only relative to a named agonist and its response.
- counteracts (BCSOR:126) BCSO:0524 Mechanism of action: this is the path from a diagnosed mechanism to an agent that opposes it without sharing a site, which is the clinically common case.
- Incoming: Physiological antagonism BCSO:0553 names this class in field 24 as the boundary it has to draw by hand; Pharmacological antagonism BCSO:0551 is the genus.

## 7. Domain profile bindings
Not warranted: interaction terminologies classify by clinical consequence and severity rather than by the intracellular convergence node that defines this class. [authoring judgment]

## 8. Physiological exemplar
Airway smooth muscle: a beta-2 agonist raises cyclic AMP and reduces myosin light-chain kinase activity, opposing the contraction driven by a Gq-coupled agonist in the same cell. Neither agent touches the other's receptor, and the opposition is surmountable in both directions, which is why the balance shifts with the relative concentrations rather than with a fixed dose ratio [S1, high] [S2, high]. The shock analogue is on the beta side of the pressor case rather than the alpha side: in a patient receiving a beta-1 agonist for inotropy together with an agent raising cytosolic calcium handling by another route, the two converge on contractility, and the net effect cannot be read from either agent's own concentration-response relationship [S1, high] [authoring judgment]. This is the structural reason the record keeps the convergence node as a required attribute.

## 9. Failure and pathophysiology
Attribution failure is the main one: with two agents, two targets and one measured response, a reduced effect can come from convergence, from target loss, from altered exposure, or from the disease, and the observation alone does not discriminate (A09) [S2, high]. Time-course failure: the target-loss form takes hours to days to establish and as long to reverse, so a plan that treats it as an immediately adjustable block will mis-time both onset and washout [S3, moderate]. Locality failure: a convergence asserted inside one cell on the strength of an organ-level observation is a scale error, and the two forms have different reversibility (A53) [S1, high]. The reasoning failure is to escalate the agonist as though the block were competitive: in the convergence form escalation partly works, in the target-loss form it cannot, because the targets are gone.

## 10. Observables and measurement
Observable: the agonist's response in the presence and absence of the antagonising agent, as a fraction, with the full concentration-response relationship where obtainable. Procedure: paired curves; a depressed maximum with little or no parallel shift is the usual signature, in contrast with the parallel shift of competitive antagonism [S4, high]. Units: response units of the declared measure, with the ratio dimensionless. Limits: the signature does not identify the node, and distinguishing the convergence form from the target-loss form needs either a direct measurement of functional target number or a washout experiment with a defined time course [S3, moderate] [S4, high].

## 11. Temporal behaviour
Convergence form: effect follows the slower of the two signalling cascades, seconds to minutes, and reverses as the agents' exposures fall [S1, high]. Target-loss form: hours to days to develop, and recovery requires resynthesis or recycling of the target, so the washout period is set by target turnover and not by agent clearance; this is why a drug of this kind can have a pharmacodynamic duration far longer than its elimination half-life [S3, moderate].

## 12. Clinical reasoning use
Question: this agent reduces the response I want, but does it do so at the receptor or further down, and can I overcome it by giving more? The class answers that the opposition sits downstream or in target number, so escalation of the agonist is partially effective at best and useless where the targets have been removed. The error from ignoring it is to attribute a blunted response to competitive block and to escalate, or to expect the block to wash out on the agent's half-life when it will wash out on target turnover [S1, high] [S3, moderate].

## 13. Intervention and pharmacological evidence
Bronchodilator relief of contractile-agonist-induced bronchoconstriction is the clinical use of the convergence form and is guideline practice [Evidence: guideline] [S5, moderate]. The functional-antagonism account of sphingosine-1-phosphate receptor modulation, in which sustained agonism causes receptor internalisation and degradation and so blocks lymphocyte egress, is stated as mechanism in the development literature for that class of agents [Evidence: mechanistic] [S3, moderate]. The prediction that pharmacodynamic recovery after a target-loss functional antagonist follows target resynthesis rather than drug clearance is mechanistic and is the basis for the washout intervals used before switching such agents [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
A second module that cancels a signal within a shared internal pathway: two controllers writing opposite adjustments to one shared variable, neither intercepting the other's input, or a component that, by repeated use, causes its own handler to be unregistered so that later calls have no effect. The two realizations differ exactly as the two biological forms do, in whether recovery follows the input's withdrawal or the handler's re-registration. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Convergence form: let the shared node carry signal S = s_A([A]) - s_B([B]) with both terms monotone in their agonists' concentrations and the response E = f(S) monotone in S. Then the antagonism depresses E without shifting the agonist's binding term, so the agonist's apparent maximum falls while its midpoint is comparatively preserved, and a dose ratio DR is not defined in the Schild sense. Target-loss form: write R_total(t) with dR_total/dt = k_syn - k_deg·R_total - k_loss([B])·R_total; in the operational model tau = R_total/K_E falls in proportion to R_total, so E_max,obs = E_max·tau/(1 + tau) falls while K_D is unchanged, and recovery time is governed by 1/(k_syn/R_ss) rather than by the agent's elimination [S4, high] [S6, high] [authoring judgment].

## 16. Parameters and ranges
- fraction of the agonist's maximal response remaining in the presence of the antagonising agent | f_E | 0 to 1; a depressed maximum rather than a shifted midpoint is the signature | dimensionless | [S4, high]
- transducer ratio, which falls in proportion to functional target number in the target-loss form | tau | system-specific; E_max,obs = E_max·tau/(1 + tau) | dimensionless | [S6, high]
- agonist dissociation constant, which functional antagonism leaves unchanged | K_D | per ligand-target pair, in concentration units | mol/L | [S6, high]
- maximal effect of the agonist, which this antagonism depresses | E_max | reduced, unlike in competitive antagonism where it is preserved | response units of the declared measure | [S4, high]
- dose ratio, which is not defined in the Schild sense for this class | DR | not computable; a parallel shift with preserved maximum would reclassify the interaction as competitive | dimensionless | [S4, high]
- time scale of recovery in the target-loss form, set by target resynthesis rather than agent clearance | t_recov | hours to days, agent and target specific | h | [S3, moderate]

## 17. Computational realization
A `FunctionalAntagonism` record `{agent_ref, agonist_ref, both target refs, form, convergence_node or loss_mechanism, cell_or_system_ref, response_measure, f_E, t_recov}` evaluated in the response block rather than the occupancy block. RT04 (type and unit checker) keeps f_E dimensionless and bounded; RT05 (semantic validator) refuses to apply a Schild dose ratio to a record of this class and refuses a convergence claim with no named node (A14); RT07 (plan composer) marks agonist escalation as partially effective in the convergence form and ineffective in the target-loss form; RT11 (monitor) separates the two forms by their time courses and times washout on target turnover, not on agent half-life; RT09 (assurance kernel) treats the target-loss form as slow to reverse when judging reversibility (A53 for the cell-versus-organ scale of the claim). [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class is needed by P018 MechanismMatched, which must accept a mechanism match that runs through a downstream node rather than through a shared target, and by P017 ReassessmentRequired, since adequate agonist exposure with a blunted response is the signature that triggers reassessment of the mechanism rather than further escalation [S7, high]. It also bears on P002 Compensated and P003 StrainedCompensation, whose channel selection must not read a functionally antagonised channel as an intact one.

## 19. Executable check
`functional_antagonism_valid(record)` requires both agents, both targets, the form, a response measure, a cell or system, and either a convergence node or a loss mechanism. It refuses a record in which the two agents are recorded at the same site, which would be competitive or allosteric antagonism; refuses to compute a Schild dose ratio for this class; refuses a convergence claim whose node is unnamed; and refuses to estimate washout in the target-loss form from the agent's elimination half-life.

## 20. Falsifier
If an agent said to antagonise functionally were shown to bind the agonist's own target, with its block abolished by a mutation at that site, the relation would be site-level and this classification wrong for that pair. For the target-loss form: if functional target number were shown to be unchanged while the block persisted, the loss mechanism would be refuted and the record would have to fall back on convergence.

## 21. Competency questions
- Is this blunted response a block at the receptor or a cancellation further downstream?
- Will raising the agonist's exposure restore the response, and if so how far?
- When the antagonising agent is stopped, does recovery follow its clearance or the target's turnover?

## 22. Axiom bindings
- A01 Contextualized identity: the relation inherits the cell or system and the response measure it was observed in.
- A09 Many-to-many manifestation: a reduced response may arise from this class, from competition, from exposure or from the disease, so the manifestation does not identify the mechanism.
- A14 Causal-claim burden: naming a convergence node is a causal claim and must state the model under which it holds.
- A53 Scale binding: a convergence asserted within one cell must not be inferred from an organ-level observation.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on drug antagonism, smooth muscle and the respiratory system (chapter and page to confirm); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics and pulmonary pharmacology chapters (edition and page to confirm); not opened in this session.
- S3: Brinkmann V, Billich A, Baumruker T, Heining P, Schmouder R, Francis G, Aradhye S and Burtin P, 2010, Fingolimod (FTY720): discovery and development of an oral drug to treat multiple sclerosis, Nature Reviews Drug Discovery 9(11):883 to 897; cited for the functional-antagonism-by-internalisation account; pages not independently verified, graded moderate.
- S4: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58; cited for the signature that distinguishes a depressed maximum from a parallel shift.
- S5: Global Initiative for Asthma, 2024, Global Strategy for Asthma Management and Prevention, available from ginasthma.org; cited for reliever bronchodilator use; report not opened in this session, graded moderate.
- S6: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S7: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P002, P003, P017 and P018.

## 24. Known gaps and limitations
Release finding: the definition joins two mechanisms, downstream convergence and agonist-induced target loss, under one class. They differ in everything a runtime cares about: surmountability, time course, what reverses them, and which measurement distinguishes them. The record keeps them as a required `form` attribute, but two classes would be cleaner and a later release should consider splitting them. Second finding: the boundary with Physiological antagonism BCSO:0553 is drawn in the definition by "in the same cell or system", and "system" is wide enough to swallow the distinction; this record uses locality of the convergence node as the operational test and records that this is authoring judgment rather than a release decision. Third: the target-loss form is mediated by Desensitization BCSO:0328, a regulatory process in M05, so an antagonism class depends on a homeostatic class; the BCSOR:026 link carries this but the direction of benefit (here the loss is the therapeutic mechanism, not a failure) is not expressible in any relation in this release. Fourth: no relation expresses "converges on", which is the actual topology of the convergence form; BCSOR:026 mediated by and BCSOR:111 inhibits together approximate it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
