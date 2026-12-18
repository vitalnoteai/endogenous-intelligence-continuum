---
id: BCSO:0532
label: Activator
module: M20
parent: BCSO:0526
constraints: A01, A04, A16, A21, A45
predicates: none
links:
  - BCSOR:120 BCSO:0536 | binds: an activator associates with a site on an enzyme, channel or transporter
  - BCSOR:122 BCSO:0529 | acts at: the non-receptor target is where its effect is initiated
  - BCSOR:121 BCSO:0013 | modulates: an activator raises the rate or probability of a declared function without supplying it
  - BCSOR:033 BCSO:0540 | an activator conflicts with an inhibitor acting on the same target, each pushing its activity the other way
  - BCSOR:126 BCSO:0114 | counteracts: an activator is chosen to oppose a mechanism whose content is insufficient catalytic, transport or conduction activity
---
# BCSO:0532 Activator

## 1. Identity
ID BCSO:0532, label Activator, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0526 Modulator.
Frozen definition: "An agent that increases the catalytic, transport or conduction activity of a non-receptor target."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A role borne by an entity, inherited from Modulator BCSO:0526: the entity is an activator only with respect to a named non-receptor target and a named activity measure. The parent fits, with the reservation that the definition restricts the role by what the target is not (not a receptor) rather than by what the agent does, which is unusual for a role class. [authoring judgment]

## 3. Scope and distinctions
An instance is a named agent raising a named activity of a named enzyme, channel or transporter: riociguat as a stimulator of soluble guanylate cyclase, a potassium channel opener such as nicorandil, a CFTR potentiator such as ivacaftor, or levosimendan as a calcium sensitiser of the cardiac myofilament [S1, moderate] [S2, moderate].
- Inhibitor BCSO:0540: the exact counterpart, reducing the same kinds of activity. The two are mutually exclusive at a given site and activity measure, not across a target with several sites.
- Agonist BCSO:0517: produces a receptor-mediated response. The frozen definition excludes receptor targets from this class, so channel openers acting through a receptor's own ion pore sit awkwardly between the two (see field 24).
- Positive allosteric modulator (BCSO:0555, Tier 2): an activator in effect, but defined by site relationship and probe dependence rather than by target kind; a PAM of a non-receptor enzyme satisfies both.
- Modulator BCSO:0526: the genus; Activator is the sign-specified case for non-receptor targets.
- Activation of a zymogen or a pathway by its physiological cascade is not an instance unless the entity is acting as an agent on a target.

## 4. Necessary conditions
- A declared non-receptor target with a measurable activity (turnover rate, conductance, transport flux). Remove it and the role has no referent (A45).
- An increase in that activity attributable to the agent's interaction with the target. Remove it and the entity is a binder or a substrate.
- A declared concentration or exposure range, because an agent can activate at one concentration and inhibit at another (A01).

## 5. Required attributes
- `entity_ref`, `target_ref`, `site_ref`, `activity_measure`, `direction` (increase), `EC50` with unit, `E_max` with unit, `mechanism_kind` (allosteric stimulation, cofactor supply, gating change, substrate sensitisation), `concentration_range_tested`, `system_ref`, and the monitoring plan for over-activation (A21).

## 6. Connections
- is_a BCSO:0526 Modulator (frozen parent).
- binds (BCSOR:120) BCSO:0536 Binding site: activation starts from occupancy of a site on the target, usually not the catalytic site itself.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the enzyme, channel or transporter is the locus of initiation, which is what separates an activator from an upstream agonist.
- modulates (BCSOR:121) BCSO:0013 Function: the object of the change is an ongoing function whose rate rises; the activator does not perform the function.
- conflicts with (BCSOR:033) BCSO:0540 Inhibitor: two agents with opposite sign on the same activity measure give a net effect that the runtime must compute rather than assume.
- counteracts (BCSOR:126) BCSO:0114 Mechanism hypothesis: when the maintained hypothesis is that a transport or catalytic step is too slow, an activator is the mechanistically matched action (P018).
- Incoming: Mechanism of action BCSO:0524 names the activating interaction; Mode of action (BCSO:0544) states the system-level consequence.

## 7. Domain profile bindings
Not warranted: external terminologies code the substance and sometimes a mechanism-of-action class, but not the relational role of raising a named activity of a named non-receptor target, so a code would name the drug rather than the role. [authoring judgment]

## 8. Physiological exemplar
Vascular smooth muscle tone in shock is the exemplar's natural site. Noradrenaline raises tone by alpha-1 receptor agonism, not by activation in this sense; the contrast is instructive, because an agent that raised the activity of soluble guanylate cyclase in the same cell would lower tone through a non-receptor target. Riociguat stimulates soluble guanylate cyclase both directly and by sensitising it to nitric oxide, and is used in pulmonary hypertension rather than in shock precisely because its effect is vasodilatation [S1, moderate] [S3, high]. In the shock case, the activator role appears instead at the myofilament: levosimendan sensitises cardiac troponin C to calcium, raising contractility without raising cytosolic calcium, which is a non-receptor target reached by a modulator rather than by an agonist [S2, moderate].

## 9. Failure and pathophysiology
Activation has a ceiling set by the target's own maximal activity, so an activator cannot exceed what the target can do: in a system whose limitation is substrate supply or downstream capacity, full activation produces no effect, which is the commonest reason an activator fails in practice [authoring judgment]. Activation can also be harmful by succeeding: unchecked channel opening dissipates the gradient the channel sits on, and calcium sensitisation that raises contractility raises myocardial oxygen demand in a hypoperfused heart [S2, moderate] [S4, high]. Where activation depends on an endogenous co-substrate, as nitric-oxide-sensitised guanylate cyclase stimulation does, loss of that co-substrate converts the agent's effect into something much smaller, so the apparent potency drifts with the patient's state [S1, moderate].

## 10. Observables and measurement
Observable: the target's activity, as turnover (mol per second per mol of target), conductance (siemens), transport flux, or a proximal product concentration such as cyclic GMP. Procedure: enzyme kinetic assay with and without the agent, patch clamp for conduction, or flux assay for transport, each over a concentration series to give EC50 and E_max for activation [S5, high]. Limits: a system-level response is not the activity; in a patient only the downstream variable, such as mean arterial pressure or cardiac index, is visible, and attributing it to target activation needs the engagement evidence of BCSO:0438 rather than the response alone (A03, A05) [S4, high].

## 11. Temporal behaviour
Onset follows the agent reaching the target and the activity change propagating to the measured variable, which is seconds for a channel, minutes for a second-messenger cascade, and longer where the effect works through synthesis [S5, high]. Offset follows dissociation for a reversible activator and target turnover for a covalent one. Sustained activation invites counter-regulation on an hours-to-days scale, by down-regulation of the target or of the pathway it feeds, which is the activator's version of tolerance [S6, high].

## 12. Clinical reasoning use
Question: can the deficit be corrected by making an existing machine run faster, rather than by supplying a new signal? Answering it separates an activator from an agonist and from substitution, and it changes what the monitoring plan must watch, because activation is bounded by the target's own ceiling and by the resource that the activated step consumes [S5, high] [authoring judgment]. The error from ignoring the class is to escalate an activator as if it were a dose-unbounded agonist, past the point at which the target is already fully active, and to miss that the limiting step moved downstream (A04).

## 13. Intervention and pharmacological evidence
Riociguat, a soluble guanylate cyclase stimulator, improved exercise capacity in pulmonary arterial hypertension in a randomised trial and is approved for that indication [Evidence: RCT] [S3, high]. Levosimendan increases contractility by calcium sensitisation, but randomised evidence in septic shock did not show a mortality benefit and showed more supraventricular arrhythmia, so a mechanistically attractive activation does not transfer into outcome benefit [Evidence: RCT] [S7, moderate]. Guideline advice in septic shock keeps inotropic support secondary to vasopressor titration and volume status, which is a statement about where the limiting step sits rather than about the activator itself [Evidence: guideline] [S4, high].

## 14. Non-biological realization
A booster on a transformation or transport operator: a flag that raises a worker pool's rate, a cache prefetcher, or a scheduler weight that makes an existing stage run faster without changing what it computes. The ceiling property transfers directly, because the stage's own maximum bounds the gain and the bottleneck then moves elsewhere. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Activation is a multiplier or a parameter shift on an existing rate law. For an enzyme target, a non-essential activator acts as v = V_max·[S]/(K_M + [S]) with V_max and K_M each scaled by a factor depending on activator occupancy, so that v_act/v_0 tends to a finite limit as activator concentration rises. In the concentration-response form shared with the rest of the module, E = E_0 + (E_max - E_0)·C^nH/(EC50^nH + C^nH) with E_max above E_0, the sign that distinguishes this class from Inhibitor BCSO:0540. For a channel, activation is an increase in open probability P_open, and the conducted current is I = N·gamma·P_open·(V - E_rev) [S5, high] [S8, high].

## 16. Parameters and ranges
- half-maximal effective concentration for activation | EC50 | agent- and target-specific, from an activity concentration series | mol/L | [S5, high]
- maximal activity attainable with the activator, the upper asymptote of its curve | E_max | bounded by the target's own maximal activity | activity units of the declared measure | [S5, high]
- fold increase in activity at saturating activator | A_fold | above 1 by definition; commonly 2 to 10 for allosteric enzyme activators | dimensionless | [authoring judgment]
- Hill slope of an activation curve | nH | about 1 for a single non-cooperative site | dimensionless | [S5, high]
- equilibrium dissociation constant of the activator for its site | K_D | per agent-site pair, in concentration units | mol/L | [S5, high]
- mean arterial pressure target against which a circulatory activator's effect is judged in septic shock | MAP_target | 65 | mmHg | [S4, high]

## 17. Computational realization
An `ActivatorRole` edge `{entity_ref, target_ref, site_ref, activity_measure, EC50, E_max, A_fold, mechanism_kind, system_ref}` plus a sign-carrying term in the target's rate model. RT03 (ontology and profile resolver) resolves the target to a non-receptor kind and refuses the role when the resolved target is a receptor acting through its own signalling, routing the case to Agonist BCSO:0517; RT04 (type and unit checker) enforces activity units and refuses to multiply an E_max in conductance units by a fold-change meant for turnover; RT05 (semantic validator) refuses an activator assertion with no activity measure and refuses a net effect for a target carrying both an activator and an inhibitor unless the composition rule is declared; RT07 (plan composer) bounds proposed escalation at the target's ceiling; RT11 (monitor) watches the resource the activated step consumes, and reports a fall in effect at unchanged exposure as a counter-regulation candidate. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. An activator is an input to P018 MechanismMatched when the maintained mechanism is a rate deficit at a named step, and to P007 ActionAdmissible through the hazard of over-activation; because activation is ceiling-bounded, P017 ReassessmentRequired should fire on a plateau at a dose below the formal maximum rather than only at the maximum [S9, high].

## 19. Executable check
`activation(target_state, agent_conc, EC50, E_max, nH)` returns predicted activity and the fraction of the target's own ceiling used. It refuses to return a value when the activity measure or its unit is missing; refuses to apply an activator model to a target resolved as a receptor acting through signal transduction; refuses to extrapolate activity above the target's declared maximal activity; and refuses to combine an activator with an inhibitor on the same measure without a declared composition rule.

## 20. Falsifier
If, in the declared system and over the declared concentration range, the target's measured activity did not rise with the agent present while target engagement was demonstrated, the activator role is false for that pair. At class level: if an agent recorded as an activator raised the system-level output while the target's own activity was unchanged or lower, the record has attributed the effect to the wrong locus.

## 21. Competency questions
- Is the deficit a rate limitation at this target, and can activating it recover the function?
- How much of the target's own ceiling does the planned exposure already use?
- What resource does the activated step consume, and will activation exhaust it?

## 22. Axiom bindings
- A01 Contextualized identity: the role holds for a named target, activity measure and concentration range.
- A04 Targeted regulation: activation names the variable it acts on, which is the target's activity, not the downstream output.
- A16 Intervention rationale: using an activator asserts that the limiting step is this target's rate.
- A21 Adverse response monitoring: over-activation and resource exhaustion are monitored alongside the intended rise.
- A45 Reference contextuality: EC50 and fold-activation are reported against a named assay, preparation and reference activity.

## 23. Source register
- S1: Stasch JP, Pacher P and Evgenov OV, 2011, Soluble guanylate cyclase as an emerging therapeutic target in cardiopulmonary disease, Circulation 123(20):2263 to 2273; not verified online in this pass.
- S2: Papp Z et al., 2012, Levosimendan: molecular mechanisms and clinical implications, International Journal of Cardiology 159(2):82 to 87; page range not independently verified.
- S3: Ghofrani HA et al., 2013, Riociguat for the treatment of pulmonary arterial hypertension, New England Journal of Medicine 369(4):330 to 340.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, enzymes and ion channels as drug targets (chapter and page to confirm); not verified online in this pass.
- S6: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter (edition and page to confirm); not verified online in this pass.
- S7: Gordon AC et al., 2016, Levosimendan for the prevention of acute organ dysfunction in sepsis, New England Journal of Medicine 375(17):1638 to 1648.
- S8: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: the definition individuates the class by what the target is not ("a non-receptor target"), which leaves agents acting on the ion pore of a ligand-gated receptor, and on receptor-associated enzymes, without a clear home: they increase conduction or catalytic activity, but their target is a receptor, so they are excluded here and are not agonists either. A later release should either define Activator by sign of effect on a named activity and let target kind be an attribute, or add a channel-opener subclass. Second finding: Activator and Inhibitor BCSO:0540 are each defined for "non-receptor targets" while Positive and negative allosteric modulator (BCSO:0555 and BCSO:0545) cover the same sign distinction for receptor targets, so the module carries two parallel sign axes split by target kind rather than one sign axis. Wanted links: BCSOR:005 BCSO:0555 Positive allosteric modulator (to state that a PAM of an enzyme realizes this role), already in scope but better placed once the sign axis is unified; BCSOR:065 BCSO:0560 or a channel-opener class, Tier 3, does not exist in this release. Relation wanted: a signed "increases activity of / decreases activity of" pair, because BCSOR:121 modulates is unsigned and BCSOR:111 inhibits has no positive counterpart, so the sign of an activator's effect currently lives only in the note text.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
