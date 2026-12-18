---
id: BCSO:0555
label: Positive allosteric modulator
module: M20
parent: BCSO:0533
constraints: A01, A21, A34, A45, A56
predicates: none
links:
  - BCSOR:120 BCSO:0534 | binds: a positive allosteric modulator occupies the allosteric site, not the orthosteric one
  - BCSOR:122 BCSO:0529 | acts at: the target whose orthosteric response it amplifies is where its effect begins
  - BCSOR:121 BCSO:0516 | modulates: it raises the apparent affinity of the orthosteric agonist, with a ceiling
  - BCSOR:121 BCSO:0521 | modulates: it can raise the orthosteric agonist's efficacy as well as, or instead of, its affinity
  - BCSOR:005 BCSO:0525 | realized in: its action is realized as modulation of an ongoing endogenous signal rather than as a signal of its own
  - BCSOR:126 BCSO:0081 | counteracts: a benzodiazepine is given in status epilepticus to oppose the self-sustaining excitatory process, by restoring inhibitory tone
---
# BCSO:0555 Positive allosteric modulator

## 1. Identity
ID BCSO:0555, label Positive allosteric modulator, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0533 Allosteric modulator.
Frozen definition: "An allosteric modulator that increases orthosteric agonist affinity and/or efficacy (PAM)."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A role borne by a ligand, defined by a positive sign of cooperativity against a named orthosteric probe. Its distinguishing property is conditionality: unlike an agonist, a pure PAM produces nothing on its own, so an instance is only meaningful where the native signal is present. [authoring judgment]

## 3. Scope and distinctions
An instance names the modulator, the target, the allosteric site and the probe: benzodiazepines at the GABA-A receptor, which increase the receptor's response to GABA without opening the channel themselves [S1, high] [S2, moderate]; cinacalcet at the calcium-sensing receptor, which increases the receptor's sensitivity to extracellular calcium [S3, moderate].
- Agonist BCSO:0517 and Partial agonist BCSO:0528: produce a response from the orthosteric site with no native signal needed. A pure PAM has no effect in the absence of the agonist, which is the safety-relevant difference and the reason an overdose of a pure PAM is bounded by the available native signal [S1, high].
- Negative allosteric modulator BCSO:0545: the same mechanism with the opposite sign; alpha and beta above 1 here, below 1 there.
- Silent allosteric modulator (BCSO:0570, Tier 3): neutral cooperativity at the same site.
- Allosteric agonist and ago-PAM behaviour: a ligand that both modulates and activates. Such an agent is not a pure PAM, and because the class as defined says only "increases affinity and/or efficacy", a record must state whether intrinsic allosteric agonism was excluded.
- Potentiation BCSO:0423: the interaction class for one agent increasing another's effect. PAM action is one mechanism of potentiation; potentiation can also arise pharmacokinetically or downstream, so the classes are not interchangeable.
- Permissive effect BCSO:0648: a hormone enabling another's action, usually through expression changes over hours. A PAM acts on the same target molecule within the time scale of binding.

## 4. Necessary conditions
- Binding at a site distinct from the orthosteric site.
- Positive cooperativity with a named orthosteric probe: alpha above 1, or beta above 1, or both.
- A saturable effect, bounded by alpha and beta; unbounded potentiation points to a different mechanism (A56: the system regime, not the ligand, then explains the behaviour).
- A present orthosteric signal, for the pure case: no native agonist, no effect. This is the condition that makes PAM action spatially and temporally selective, since it acts only where and when the native signal is active.

## 5. Required attributes
- `modulator_ref`, `target_ref`, `allosteric_site_ref`, `probe_ref`, `alpha`, `beta`, `K_B`, `intrinsic_allosteric_agonism` (boolean, with evidence), `system_ref`, `response_measure`, `subtype_selectivity` where the target has subunit variants, `time` of measurement.

## 6. Connections
- is_a BCSO:0533 Allosteric modulator (frozen parent).
- binds (BCSOR:120) BCSO:0534 Allosteric site: the benzodiazepine site at the GABA-A receptor is the textbook instance of such a locus [S1, high].
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the effect begins as a conformational change in the whole target, which is why the consequence appears at the orthosteric site.
- modulates (BCSOR:121) BCSO:0516 Affinity: the apparent affinity of the orthosteric agonist rises by a factor bounded by alpha.
- modulates (BCSOR:121) BCSO:0521 Efficacy: where beta exceeds 1, more stimulus is generated per occupied orthosteric site, raising the attainable response.
- realized in (BCSOR:005) BCSO:0525 Modulation: the action is the module genus exactly, a change in the gain and sensitivity of an ongoing function without supplying that function.
- counteracts (BCSOR:126) BCSO:0081 Pathological process: in status epilepticus a benzodiazepine is chosen because the diagnosed mechanism is self-sustaining excitation with failing inhibition, and raising the response to available GABA opposes it; the link records the mechanistic rationale, not an achieved effect.
- Incoming: Allosteric modulator BCSO:0533 is the parent; Potentiation BCSO:0423 is the interaction class its effect realizes when a second agent is present; Modulatory signal BCSO:0633 and Gain modulation BCSO:0631 in M22 are its endogenous counterparts.

## 7. Domain profile bindings
Not warranted: substance terminologies code the drug and its therapeutic class, not the site at which it acts or the sign of its cooperativity, which is the whole content of this class. [authoring judgment]

## 8. Physiological exemplar
Benzodiazepines at the GABA-A receptor. The drug binds at an interface distinct from the GABA site and increases the frequency of channel opening produced by GABA, so inhibitory chloride conductance rises wherever and whenever GABA is being released; with no GABA, the drug opens nothing [S1, high] [S2, moderate]. Two properties follow and are the reasons the class matters. The effect is spatially and temporally shaped by the native signal, so inhibition is enhanced in active synapses rather than imposed uniformly. And the effect has a ceiling set by cooperativity, which is the mechanistic reason that benzodiazepine overdose alone is, in general, less lethal in respiratory terms than barbiturate overdose, where the agent can open the channel directly as an orthosteric agonist at higher concentrations [S1, high] [S4, high].
The shared pressor and beta-blocker case does not contain a PAM; that is a fact about shock care rather than a gap in this record, and no part of this record claims otherwise. The nearest honest contact point is that a PAM is what one would want in order to raise the response to an endogenous catecholamine without imposing a fixed infusion, and that no such agent is in clinical use for vascular tone [authoring judgment].

## 9. Failure and pathophysiology
A PAM fails when the native signal fails: if the endogenous agonist is absent or exhausted, there is nothing to potentiate, and the agent is inert at any dose. In status epilepticus this is the receptor-trafficking failure mode, where prolonged seizures reduce the synaptic GABA-A receptor pool and benzodiazepine responsiveness falls with time from onset, which is the pharmacological reason early treatment matters [S5, moderate] [S4, high]. Sustained PAM exposure also produces tolerance and, on withdrawal, rebound of the function that was being amplified [S1, high]. Finally, probe and subtype dependence means a PAM characterised at one receptor subtype or against one agonist may behave differently at another, so a claim transported without the subtype is unreliable [S6, high].

## 10. Observables and measurement
The signature is a leftward shift of the orthosteric agonist curve, or a rise in its maximum, that saturates as the modulator concentration rises: the limiting shift is alpha and the limiting ceiling change is set by beta [S6, high] [S7, high]. Measured by fitting an allosteric model to a concentration-response surface in modulator and agonist, which is the only way alpha and beta are separable [S7, high]. Functionally, at the single-channel level the mechanism is read as a change in opening frequency rather than in conductance or open time, which distinguishes a benzodiazepine-type PAM from agents that act on the pore [S1, high]. Limits: in the absence of agonist a pure PAM gives no signal, so an assay run without the probe will report nothing and must not be read as inactivity [S6, high].

## 11. Temporal behaviour
The modulatory effect follows the modulator's own site occupancy, so it begins within minutes of an intravenous benzodiazepine and decays with its distribution and elimination; its physiological expression, however, is as fast as the native signal it amplifies, because it does nothing between bursts of that signal [S1, high] [S4, high]. On longer scales the amplified function adapts: receptor regulation and tolerance over days, and rebound of the unamplified function on withdrawal [S1, high].

## 12. Clinical reasoning use
Question: does this patient need a signal supplied, or the existing signal made more effective? Where the native signal is present but insufficient, a PAM preserves its timing and location, which an exogenous agonist does not. Ignoring the class produces two errors: expecting an effect where the native signal is absent, and reading a plateau as under-dosing when the agent's cooperativity ceiling has been reached [S1, high] [S6, high]. The time-dependence lesson is the sharpest clinical one: because the amplifiable target population itself can fall, a PAM's window can close, and a dose that would have worked earlier may not work later [S5, moderate].

## 13. Intervention and pharmacological evidence
Benzodiazepines are first-line for early status epilepticus, and guidelines emphasise prompt administration at adequate dose, with efficacy falling as seizure duration rises [Evidence: guideline] [S4, high]. Randomised comparisons established intravenous and intramuscular benzodiazepine routes as effective first-line therapy for prehospital status epilepticus [Evidence: RCT] [S8, moderate]. The claim that PAM action preserves the native signal's spatial and temporal pattern, and that its effect is bounded by cooperativity, is receptor pharmacology rather than trial evidence [Evidence: mechanistic] [S6, high] [S7, high]. Reduced benzodiazepine responsiveness with prolonged seizures is supported by experimental work on receptor trafficking and is the mechanistic basis of the time-critical recommendation [Evidence: mechanistic] [S5, moderate].

## 14. Non-biological realization
A gain booster that is active only when the native signal is present: an adapter that multiplies a module's response to its primary input, contributing nothing when that input is silent, with a saturating multiplier. It is the natural translation of "amplify what the system is already doing" as opposed to "inject a new command", and its failure mode translates too: it does nothing when the pathway it amplifies has gone quiet. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Allosteric ternary complex model with orthosteric ligand A (dissociation constant K_D) and modulator B (dissociation constant K_B): the apparent orthosteric dissociation constant is K_app = K_D·(1 + B/K_B)/(1 + alpha·B/K_B), which tends to K_D/alpha as B rises, so for a PAM alpha > 1 and the affinity gain is bounded by alpha. Orthosteric occupancy is f_occ = A/(A + K_app). Where efficacy is modulated the transducer ratio becomes beta·tau and the attainable response rises to E_max·beta·tau/(1 + beta·tau) for beta > 1. The pure-PAM condition is the absence of any term independent of A: with A = 0 the predicted response is the system baseline whatever B is, which is the formal statement of conditionality and the equation a validator should check [S6, high] [S7, high].

## 16. Parameters and ranges
- modulator dissociation constant at the allosteric site | K_B | per modulator-target pair, in concentration units | mol/L | [S7, high]
- orthosteric agonist dissociation constant modulated by the agent | K_D | per agonist-target pair, in concentration units | mol/L | [S7, high]
- affinity cooperativity factor | alpha | above 1 for a positive allosteric modulator; 1 is neutral | dimensionless | [S6, high]
- efficacy cooperativity factor | beta | above 1 where the modulator raises the probe's efficacy; 1 leaves it unchanged | dimensionless | [S6, high]
- limiting fold gain in apparent agonist affinity as the modulator saturates | shift_max | alpha | dimensionless | [S6, high]
- occupied fraction of the allosteric site at which half the maximal modulation is reached | f_occ | 0.5, at [B] = K_B | dimensionless | [S7, high]
- predicted response of a pure positive allosteric modulator in the absence of the orthosteric agonist | E_max | 0 above baseline | response units of the declared measure | [S6, high]
- intramuscular midazolam dose for an adult in prehospital status epilepticus in the trial that established the route (fixed dose, not weight-based) | D_midazolam | 10 | mg | [S8, moderate]

## 17. Computational realization
A `PositiveAllostericModulator` role record `{modulator_ref, target_ref, allosteric_site_ref, probe_ref, K_B, alpha, beta, intrinsic_allosteric_agonism, system_ref, response_measure, subtype}` plus a cooperativity term in the occupancy and response blocks. RT04 (type and unit checker) enforces dimensionless positive cooperativity fields; RT05 (semantic validator) refuses a PAM assertion with no probe and no subtype where the target has subunit variants, and refuses to transport alpha across probes (A45); RT07 computes the bounded affinity gain and returns a baseline response when the native agonist concentration is zero, which is the conditionality check; RT11 (monitor) carries the native-signal availability as a precondition channel, so that loss of the amplifiable signal is reported as a mechanism failure rather than as non-response (A21); RT09 (assurance kernel) records the cooperativity ceiling as a bound on the achievable effect, so escalation plans cannot assume unbounded potentiation. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. The conditionality of a PAM is a precondition input to P007 ActionAdmissible: an action whose mechanism requires a native signal is not admissible where that signal is absent, and the absence is checkable [S9, high]. It is also a mechanism-side input to P018 MechanismMatched, where the rationale must name the site, the probe and the sign of cooperativity rather than only the target, and to P017 ReassessmentRequired, because loss of response at unchanged exposure points to loss of the amplifiable target population rather than to a dosing error.

## 19. Executable check
`pam_effect(A, K_D, B, K_B, alpha, beta)` returns the apparent affinity, the bounded shift and the modulated ceiling. It refuses to predict any effect above baseline when the orthosteric agonist concentration is zero and no intrinsic allosteric agonism is declared; refuses a PAM record with alpha and beta both equal to 1; refuses to extrapolate potentiation beyond alpha or beta; refuses a PAM claim with no probe and, for a multi-subunit target, no subtype named; and refuses to treat a null result from an agonist-free assay as evidence of inactivity.

## 20. Falsifier
If an agent recorded as a pure positive allosteric modulator produced a response in a system with the orthosteric agonist absent or fully blocked, it has intrinsic activity and is not a pure PAM. If its potentiation of the agonist curve grew without bound as its own concentration rose, with no plateau, the mechanism is not allosteric. At instance level: if mutation of the claimed allosteric site left the effect intact while orthosteric-site mutation abolished it, the site assignment is wrong.

## 21. Competency questions
- Is the native signal this agent amplifies present in this patient now, and has it been shown to be?
- How much potentiation can this agent produce at most, and are we at that bound?
- Has the amplifiable target population changed over the course of this illness, so that the same dose no longer works?

## 22. Axiom bindings
- A01 Contextualized identity: the role holds against a named probe, target, site, subtype and system.
- A21 Adverse response monitoring: the amplified function and its rebound on withdrawal both need monitoring, since neither follows from the dose alone.
- A34 Semantic determinacy: alpha and beta need declared domains and a neutral value of 1, and the pure-PAM condition needs a checkable zero-agonist prediction.
- A45 Reference contextuality: cooperativity is reported against a named probe and preparation and is not transportable without declaration.
- A56 Regime awareness: a modulator's observable effect depends on the regime of the function it modulates, so the same agent looks inert in a quiescent system and strong in an active one.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on amino acid transmitters, anxiolytics and hypnotics, and on drug action at ion channels (chapter and page to confirm).
- S2: Diazepam injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology and indications sections (label version and revision date to confirm).
- S3: Cinacalcet tablets, US prescribing information, DailyMed, National Library of Medicine; mechanism of action section describing increased sensitivity of the calcium-sensing receptor to extracellular calcium (label version and revision date to confirm).
- S4: Glauser T et al., 2016, Evidence-based guideline: treatment of convulsive status epilepticus in children and adults, Epilepsy Currents 16(1):48 to 61; American Epilepsy Society guideline.
- S5: Naylor DE, Liu H and Wasterlain CG, 2005, Trafficking of GABA-A receptors, loss of inhibition, and a mechanism for pharmacoresistance in status epilepticus, Journal of Neuroscience 25(34):7724 to 7733; experimental model, not re-extracted for this record.
- S6: May LT, Leach K, Sexton PM and Christopoulos A, 2007, Allosteric modulation of G protein-coupled receptors, Annual Review of Pharmacology and Toxicology 47:1 to 51.
- S7: Christopoulos A and Kenakin T, 2002, G protein-coupled receptor allosterism and complexing, Pharmacological Reviews 54(2):323 to 374.
- S8: Silbergleit R et al., 2012, Intramuscular versus intravenous therapy for prehospital status epilepticus, New England Journal of Medicine 366(7):591 to 600 (RAMPART); dose and outcome details not re-extracted for this record.
- S9: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: the definition does not state the property that makes the class worth having, namely conditionality on the presence of the orthosteric agonist. As written, an ago-PAM with intrinsic activity satisfies the definition, so the record carries the pure-PAM condition in fields 4, 15 and 19 rather than inheriting it. Second finding: "affinity and/or efficacy" bundles two mechanisms with different signatures and different parameters; alpha and beta must be recorded separately, and the class that properly bears them, Allosteric cooperativity BCSO:0558, is Tier 3. Third: subtype selectivity, which decides whether a PAM claim transports between receptor variants, has no class in this release; Selectivity BCSO:0531 is about targets rather than subunit composition. Fourth: the running shock exemplar contains no positive allosteric modulator, so the exemplar here is from GABA-A pharmacology, stated as such rather than forced. Wanted links: BCSOR:077 BCSO:0558 Allosteric cooperativity, Tier 3; BCSOR:018 BCSO:0569 Probe dependence, Tier 3; BCSOR:033 BCSO:0570 Silent allosteric modulator, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
