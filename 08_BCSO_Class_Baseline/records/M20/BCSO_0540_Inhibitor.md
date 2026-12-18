---
id: BCSO:0540
label: Inhibitor
module: M20
parent: BCSO:0526
constraints: A01, A04, A16, A21, A45
predicates: none
links:
  - BCSOR:120 BCSO:0536 | binds: an inhibitor associates with a site on an enzyme, channel or transporter
  - BCSOR:122 BCSO:0529 | acts at: the non-receptor target is where its effect is initiated
  - BCSOR:111 BCSO:0013 | inhibits: an inhibitor impedes the function the target carries out
  - BCSOR:033 BCSO:0532 | an inhibitor conflicts with an activator acting on the same target activity
  - BCSOR:126 BCSO:0114 | counteracts: an inhibitor is chosen to oppose a mechanism whose content is excessive catalytic, transport or conduction activity
  - BCSOR:018 BCSO:0516 | constrained by: the inhibitor's affinity for its site sets the concentration at which inhibition appears
---
# BCSO:0540 Inhibitor

## 1. Identity
ID BCSO:0540, label Inhibitor, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0526 Modulator.
Frozen definition: "An agent that reduces the catalytic, transport or conduction activity of a non-receptor target."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A role borne by an entity, inherited from Modulator BCSO:0526, held with respect to a named non-receptor target and a named activity measure. The parent fits; as with Activator BCSO:0532, the definition individuates partly by what the target is not. [authoring judgment]

## 3. Scope and distinctions
An instance is a named agent reducing a named activity of a named enzyme, channel or transporter: tranexamic acid blocking the lysine binding sites of plasminogen, omeprazole inactivating the gastric H+/K+-ATPase, aspirin acetylating cyclo-oxygenase-1, a sodium channel blocker such as lidocaine, a reuptake inhibitor at a monoamine transporter [S1, high] [S2, high].
- Activator BCSO:0532: the sign-opposite counterpart on the same kinds of target.
- Antagonist BCSO:0518: reduces another ligand's action at a receptor. The split between Antagonist and Inhibitor in this module is by target kind, not by what the agent does, so a channel blocker is an inhibitor and a receptor blocker is an antagonist even where the pharmacology is the same (see field 24).
- Competitive antagonism BCSO:0537, Non-competitive antagonism BCSO:0546 and Irreversible antagonism BCSO:0542: enzyme inhibition has exactly parallel kinetic classes (competitive, non-competitive, uncompetitive, mixed, irreversible), which this release does not carry for non-receptor targets, so the kinetic kind must live in an attribute.
- Modulator BCSO:0526: the genus.
- Pathway inhibition (BCSO:0606, Tier 2, M21): inhibition of an elimination pathway, which is a pharmacokinetic interaction mechanism; the agent there bears this role and the consequence is an exposure change rather than a direct effect.
- Negative allosteric modulator (BCSO:0545, Tier 2): the receptor-side counterpart of allosteric enzyme inhibition.
- Substrate depletion and product inhibition by the system's own metabolites are not instances unless the entity is acting as an agent on a target.

## 4. Necessary conditions
- A declared non-receptor target with a measurable activity. Remove it and the role has no referent (A45).
- A reduction of that activity attributable to the agent's interaction with the target. Remove it and the entity is a binder or a substrate.
- A declared kinetic kind and reversibility, because these decide whether the inhibition is surmountable by substrate and how long it outlasts exposure [S1, high].

## 5. Required attributes
- `entity_ref`, `target_ref`, `site_ref`, `activity_measure`, `direction` (decrease), `K_i` or `IC50` with the substrate concentration it was measured at, `kinetic_kind` (competitive, non-competitive, uncompetitive, mixed, irreversible), `reversibility`, `E_max` of inhibition (whether activity can be driven to zero), `system_ref`, monitoring plan (A21).

## 6. Connections
- is_a BCSO:0526 Modulator (frozen parent).
- binds (BCSOR:120) BCSO:0536 Binding site: inhibition starts from occupancy, at the catalytic site for a competitive inhibitor and elsewhere for the others, which is why the site must be recorded and not just the target.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the enzyme, channel or transporter is the locus of initiation.
- inhibits (BCSOR:111) BCSO:0013 Function: the function the target carries out is impeded, and the degree depends on substrate or ion gradient as well as on the inhibitor.
- conflicts with (BCSOR:033) BCSO:0532 Activator: two agents with opposite sign on one activity measure give a net effect the runtime must compute.
- counteracts (BCSOR:126) BCSO:0114 Mechanism hypothesis: where the maintained hypothesis names an excessive or inappropriate catalytic, transport or conduction activity, an inhibitor is the mechanistically matched action (P018). In the shared case, hyperfibrinolysis after major trauma is such a mechanism and an antifibrinolytic is the matched agent.
- constrained by (BCSOR:018) BCSO:0516 Affinity: K_i is the affinity of the inhibitor for its site, and IC50 relates to it through the substrate concentration, which is why the two are not interchangeable.
- Incoming: Mechanism of action BCSO:0524 names the inhibiting interaction; Pathway inhibition in M21 is realized by agents bearing this role.

## 7. Domain profile bindings
Not warranted: external terminologies carry mechanism-of-action classes for some drug groups but not the relational role of reducing a named activity of a named non-receptor target with a stated kinetic kind, so a code would name the drug rather than the role. [authoring judgment]

## 8. Physiological exemplar
Tranexamic acid in major traumatic haemorrhage is the exemplar's own inhibitor. It is a lysine analogue that occupies the lysine binding sites of plasminogen, preventing its binding to fibrin and so its activation to plasmin, which reduces fibrinolysis; the target is a zymogen and its interaction surface, not a receptor [S2, high] [S3, high]. In the same patient, a proton pump inhibitor given for stress ulcer prophylaxis irreversibly inactivates the gastric H+/K+-ATPase, so acid secretion recovers only as new pumps are made, over a day or more, which is the characteristic time signature of irreversible inhibition and is entirely unlike the minutes-long offset of esmolol at a receptor [S1, high].

## 9. Failure and pathophysiology
Inhibition fails or harms in characteristic ways. Competitive inhibition is surmounted when substrate concentration rises, so the degree of inhibition is not fixed; with a substrate that surges during illness, the same inhibitor dose gives less inhibition when it is most needed [S1, high]. Irreversible inhibition does not wash out with the drug: the effect outlasts exposure until the target is resynthesised, so an agent with a short half-life can have a multi-day effect, as aspirin's platelet inhibition does over the platelet lifespan [S1, high] [S4, high]. Complete inhibition of a pathway that the system also needs produces mechanism-based harm, which belongs to On-target effect BCSO:0549 rather than to selectivity failure. Finally, inhibition of an elimination pathway changes another agent's exposure instead of producing a direct effect, which is a different failure channel again [S5, high].

## 10. Observables and measurement
Observable: the residual activity of the target, as turnover, conductance or transport flux, or a downstream marker such as viscoelastic lysis parameters for antifibrinolysis. Procedure: activity assay over an inhibitor concentration series to give IC50 at a stated substrate concentration, with K_i obtained either from the Cheng-Prusoff relation or from a full kinetic analysis that also returns the kinetic kind; for irreversible inhibitors, the inactivation rate constants k_inact and K_I rather than an equilibrium constant [S6, moderate] [S7, high]. Units: activity units; K_i and IC50 in mol/L; k_inact per second. Limits: an IC50 without its substrate concentration is uninterpretable for a competitive inhibitor, and an equilibrium constant is meaningless for an irreversible one (A43) [S6, moderate].

## 11. Temporal behaviour
Onset follows the agent reaching the target: minutes for a reversible inhibitor, and for an irreversible one the time for inactivation to accumulate at the achieved exposure. Offset is the discriminating feature: reversible inhibition tracks clearance, irreversible inhibition tracks target resynthesis, which is hours to days and independent of the drug's half-life [S1, high] [S4, high]. In the trauma exemplar, timing of the intervention itself is critical: the benefit of early antifibrinolysis falls with delay and late administration has been associated with harm in the fibrinolysis context, so the temporal window belongs to the record as much as the mechanism [S3, high].

## 12. Clinical reasoning use
Question: is the problem too much activity at an identified step, and can that step be slowed? Answering it picks the inhibitor and sets expectations: a competitive inhibitor will be surmounted if the substrate rises, an irreversible one will outlast the dose, and inhibiting a step the system needs will produce predictable on-target harm [S1, high]. The error from ignoring the class is to stop an inhibitor and assume its effect stops with it, which is wrong for every irreversible agent, and to escalate a competitive inhibitor without noticing that substrate concentration, not dose, is the limiting variable (A04) [S1, high].

## 13. Intervention and pharmacological evidence
Tranexamic acid given early in traumatic haemorrhage reduced all-cause mortality in a large randomised trial, with benefit concentrated in early administration and no excess of vascular occlusive events reported there, and it is recommended in European trauma guidance [Evidence: RCT] [S8, moderate] [Evidence: guideline] [S3, high]. Aspirin's irreversible inhibition of platelet cyclo-oxygenase-1, with recovery over platelet turnover, is the standard mechanistic illustration of an effect that outlasts exposure [Evidence: mechanistic] [S4, high]. Inhibition of elimination pathways as a mechanism of pharmacokinetic interaction is established and is the basis for interaction labelling [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
A throttle on a transformation, routing or transport operator: a rate limiter on a worker pool, a filter that drops a class of messages, or a feature flag that disables a stage. The two transferable distinctions are surmountability, since a limiter that yields to higher input pressure behaves like a competitive inhibitor, and persistence, since a disabled stage stays disabled after the flag is reverted only if the revert does not restore it, which is the computational analogue of resynthesis. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
For a reversible competitive inhibitor of an enzyme, v = V_max[S]/(K_M(1 + [I]/K_i) + [S]), so inhibition is surmounted as [S] rises and V_max is unchanged; for a non-competitive inhibitor, V_max is divided by (1 + [I]/K_i) and K_M is unchanged, so inhibition is insurmountable. IC50 depends on both K_i and the assay substrate concentration, which for the competitive case gives the Cheng-Prusoff relation IC50 = K_i(1 + [S]/K_M). For an irreversible inhibitor the relevant description is kinetic rather than equilibrium: the inactivation rate is k_obs = k_inact[I]/(K_I + [I]), and recovery of activity follows target resynthesis with its own rate constant. In the module's shared concentration-response form, inhibition is the same sigmoid with E_max below E_0 [S6, moderate] [S7, high] [S1, high].

## 16. Parameters and ranges
- inhibition constant, the affinity of the inhibitor for its site | K_i | per inhibitor-target pair, in concentration units | mol/L | [S7, high]
- half-maximal inhibitory concentration at a stated substrate concentration | IC50 | K_i(1 + [S]/K_M) for competitive inhibition; meaningless without the substrate concentration | mol/L | [S6, moderate]
- equilibrium dissociation constant of the inhibitor for its site, where measured by binding rather than activity | K_D | per inhibitor-site pair, in concentration units | mol/L | [S7, high]
- maximal attainable inhibition, the lower asymptote of the inhibition curve | E_max | 0 residual activity for a complete inhibitor; above 0 where inhibition is partial or allosterically capped | activity units of the declared measure | [S7, high]
- inactivation rate constant for an irreversible inhibitor | k_inact | agent- and target-specific; equilibrium constants do not apply | per second | [S1, high]
- time to recovery of activity after irreversible inhibition, set by target turnover rather than by drug clearance | t_recovery | about 7 to 10 days for platelet cyclo-oxygenase after aspirin, over the platelet lifespan | days | [S4, high]
- time window within which antifibrinolytic inhibition in trauma retains benefit | t_window_TXA | within 3 | hours of injury | [S3, high]

## 17. Computational realization
An `InhibitorRole` edge `{entity_ref, target_ref, site_ref, activity_measure, K_i, IC50 with substrate_conc, kinetic_kind, reversibility, k_inact, E_max, system_ref}` plus a sign-carrying term in the target's rate model. RT03 (ontology and profile resolver) resolves the target as non-receptor and routes receptor cases to Antagonist BCSO:0518; RT04 (type and unit checker) refuses an IC50 with no substrate concentration and refuses to use an equilibrium constant for an agent declared irreversible (A43); RT05 (semantic validator) refuses an inhibitor assertion with no activity measure, refuses to score inhibition as surmountable when the kinetic kind is non-competitive or irreversible, and refuses a net effect for a target carrying both an inhibitor and an activator unless the composition rule is declared; RT07 (plan composer) computes the offset of an irreversible inhibitor from target turnover rather than from half-life; RT09 (assurance kernel) treats persisting irreversible inhibition as an active contraindication context after the agent has been stopped (A18 is not bound here, but the hazard is carried through A21); RT11 (monitor) watches the substrate or gradient that surmounts the inhibition. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. An inhibitor is an input to P018 MechanismMatched where the maintained mechanism is excessive activity at a named step; to P007 ActionAdmissible, through the hazard of inhibiting a step the system needs; and to P017 ReassessmentRequired, because apparent nonresponse to a competitive inhibitor can be substrate surmounting it rather than true nonresponse [S9, high].

## 19. Executable check
`inhibition(target_state, inhibitor_conc, K_i, kinetic_kind, substrate_conc)` returns predicted residual activity and whether the inhibition is surmountable. It refuses to compute from an IC50 with no substrate concentration for a competitive inhibitor; refuses to apply an equilibrium model to an agent declared irreversible, requiring k_inact and a resynthesis rate instead; refuses to predict offset from drug half-life for an irreversible inhibitor; refuses an inhibition assertion with no activity measure; and refuses to combine an inhibitor with an activator on the same measure without a declared composition rule.

## 20. Falsifier
If, in the declared system and over the declared concentration range, the target's measured activity did not fall with the agent present while engagement was demonstrated, the inhibitor role is false for that pair. At class level: if an agent recorded as an irreversible inhibitor recovered full target activity as soon as the agent was cleared, with no resynthesis possible in that interval, the reversibility attribute, and with it the predicted duration, is wrong.

## 21. Competency questions
- Is excessive activity at this target the mechanism, and will slowing it change the outcome?
- Can rising substrate or gradient surmount this inhibition, and is that happening in this patient?
- When the agent is stopped, does the effect stop with it, or does it persist until the target is remade?

## 22. Axiom bindings
- A01 Contextualized identity: the role holds for a named target, activity measure, kinetic kind and system.
- A04 Targeted regulation: inhibition names the activity it acts on, not the downstream output.
- A16 Intervention rationale: using an inhibitor asserts that activity at this target is the mechanism to oppose.
- A21 Adverse response monitoring: inhibiting a step the system needs is monitored as a mechanism-based hazard.
- A45 Reference contextuality: K_i, IC50 and the substrate concentration are reported against a named assay and preparation.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, enzymes as drug targets, haemostasis and antiplatelet agents (chapter and page to confirm); not verified online in this pass.
- S2: Tranexamic acid injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section (label version and revision date to confirm); not verified online in this pass.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: Patrono C, Garcia Rodriguez LA, Landolfi R and Baigent C, 2005, Low-dose aspirin for the prevention of atherothrombosis, New England Journal of Medicine 353(22):2373 to 2383; page range not independently verified.
- S5: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; drug metabolism and interactions chapters (edition and page to confirm); not verified online in this pass.
- S6: Cheng Y and Prusoff WH, 1973, Relationship between the inhibition constant (Ki) and the concentration of inhibitor which causes 50 per cent inhibition (I50) of an enzymatic reaction, Biochemical Pharmacology 22(23):3099 to 3108.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32; effect sizes summarised from knowledge, not re-read in this pass.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: Inhibitor and Antagonist BCSO:0518 are divided by target kind rather than by what the agent does, so a sodium channel blocker is an inhibitor and a receptor blocker is an antagonist even where the mechanism, the kinetics and the clinical reasoning are identical; worse, the antagonism process classes (competitive, non-competitive, irreversible) attach only to receptor antagonism, so enzyme inhibition kinetics, which are the better-developed theory of the two, have no classes at all in this release and must be carried in an attribute. A later release should either generalise the antagonism process tree to all targets or add inhibition-kinetic subclasses. Second finding: the definition says "reduces the activity", with no requirement that the reduction be attributable to the agent's interaction with that target, so an agent reducing activity by depleting a cofactor satisfies the wording; the record adds attribution as a necessary condition. Third finding: irreversible inhibition is the clinically dominant case for several major drug classes but has no class here, while Irreversible antagonism BCSO:0542 exists for receptors; the asymmetry is the same one as above. Wanted links: BCSOR:065 BCSO:0562 Half-maximal inhibitory concentration, Tier 3, the value this role is usually quantified by; BCSOR:005 BCSO:0606 Pathway inhibition, Tier 2 in M21, which is realized by an agent bearing this role and which should be linked once that record exists. Relation wanted: a signed "decreases activity of" counterpart to a positive "increases activity of", so that sign does not live only in the note text.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
