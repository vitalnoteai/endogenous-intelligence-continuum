---
id: BCSO:0573
label: Uncompetitive antagonism
module: M20
parent: BCSO:0551
constraints: A01, A17, A34, A56
predicates: none
links:
  - BCSOR:045 BCSO:0519 | the block requires prior completion of agonist binding, since the antagonist's site exists only in the activated target
  - BCSOR:026 BCSO:0536 | mediated by: the site occupied is one presented by the activated target, typically within an open channel
  - BCSOR:111 BCSO:0636 | inhibits: it impedes signal transduction in proportion to how active that transduction already is
  - BCSOR:043 BCSO:0517 | interacts with: the agonist is both the condition for the block and its target, which is what makes the block use-dependent
  - BCSOR:122 BCSO:0529 | acts at: the pharmacological target, in its activated state rather than its resting one
  - BCSOR:126 BCSO:0114 | counteracts: use-dependent block is chosen to oppose a diagnosed mechanism of pathological over-activation while sparing normal activity
---
# BCSO:0573 Uncompetitive antagonism

## 1. Identity
ID BCSO:0573, label Uncompetitive antagonism, module M20 Pharmacodynamics & Modulation, release parent BCSO:0551 Pharmacological antagonism.
Release definition (RC-3.0 draft, Tier 3): "Antagonism requiring prior agonist activation of the target, so that block grows with agonist activity (use-dependence)."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A relation realised in binding to a state of the target that only agonist activation creates. It inherits from Pharmacological antagonism BCSO:0551 and is the one subclass whose magnitude rises rather than falls as agonist concentration rises, which inverts the usual surmountability reasoning. [authoring judgment]

## 3. Scope and distinctions
An instance is one antagonist, one target, one agonist and one activity regime: open-channel block of an NMDA-type glutamate receptor by memantine or ketamine, and use-dependent block of voltage-gated sodium channels by local anaesthetics and class I antiarrhythmics, which is the same principle with voltage rather than ligand as the activator [S1, high] [S2, high] [S3, moderate].
- Competitive antagonism BCSO:0537: block falls as agonist concentration rises. Here it grows, so the two behave oppositely under exactly the circumstance that matters clinically, a rising agonist concentration.
- Non-competitive antagonism BCSO:0546: insurmountable block not requiring activation. The separating test is whether the block develops only with activity: pre-incubation without agonist leaves an uncompetitive antagonist without access to its site.
- Irreversible antagonism BCSO:0542: permanence, not state dependence. An uncompetitive antagonist is reversible, but only when the target opens again, which is why offset is also use-dependent.
- Negative allosteric modulator BCSO:0545: binds a distinct site but without requiring activation, and depresses response in both quiescent and active states.
- Partial agonist BCSO:0528 and Neutral antagonist BCSO:0568: entity roles at the resting target; this class is a process-level relation at the activated one.
- Target residence time BCSO:0572: the trapped form, where the target closes around the bound antagonist, makes the functional dissociation depend on reactivation, so the two classes interact in determining offset.

## 4. Necessary conditions
- An activated target state that presents the binding site, which agonist action creates; without prior activation the antagonist has no access, and this is a mandatory precondition rather than a modifier (A17).
- A declared activity regime, because the degree of block is a function of how often the target is activated and not only of the two concentrations.
- Reversibility conditional on reactivation, so that offset as well as onset is activity-dependent.
- A declared response measure and system, since the regime that produces a therapeutic block in one tissue may produce none in another (A56 for the regime dependence itself).

## 5. Required attributes
- `antagonist_ref`, `agonist_ref`, `target_ref`, `site_state` (open, activated, desensitized), `activity_regime` (frequency, duty cycle or agonist concentration profile), `K_block` at a stated activity, `trapping` (boolean), `onset_dependence`, `offset_dependence`, `response_measure`, `system_ref`, `source_ref`.

## 6. Connections
- is_a BCSO:0551 Pharmacological antagonism (release parent).
- requires prior completion of (BCSOR:045) BCSO:0519 Binding: the agonist's binding, and the activation it produces, must have happened for the antagonist's site to exist.
- mediated by (BCSOR:026) BCSO:0536 Binding site: the site is one presented only by the activated target, characteristically inside an open channel pore.
- inhibits (BCSOR:111) BCSO:0636 Signal transduction: the impeded process is the same transduction whose activity grants the antagonist access, which is the feedback that defines use-dependence.
- interacts with (BCSOR:043) BCSO:0517 Agonist: the agonist is simultaneously the condition for the block and the party blocked.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the effect is initiated at the target in its activated state, so a target reference without a state is insufficient for this class.
- counteracts (BCSOR:126) BCSO:0114 Mechanism hypothesis: the class sits on the path from a diagnosed mechanism of pathological over-activation to an agent chosen because it blocks only what is over-active, which is the rationale that justifies its use.
- Incoming: Non-competitive antagonism BCSO:0546 names this class as a wanted link in its field 24; Pharmacological antagonism BCSO:0551 is the genus.

## 7. Domain profile bindings
Not warranted: clinical terminologies code the agents and their indications, not the state dependence of binding that distinguishes this class from other antagonism. [authoring judgment]

## 8. Physiological exemplar
Open-channel block at NMDA-type glutamate receptors. The antagonist enters the pore only while the channel is open, so under normal phasic synaptic transmission little block accumulates, while under sustained pathological activation block builds and persists; this activity dependence, together with a moderate affinity and fast unblocking kinetics, is the standard mechanistic account of why one such agent is tolerated clinically where higher-affinity pore blockers are not [S1, high] [S2, high]. The sodium-channel analogue is the same logic in an electrically excitable tissue: block accumulates at high firing or heart rates and resolves at low ones, which is why agents of that kind affect tachyarrhythmias more than normal rhythm [S3, moderate] [S4, high]. In the haemorrhage and shock exemplar the class does not describe the pressor or the beta-blocker, both of which act at resting targets; it is included in this module because the baseline's general claim, that antagonism is surmountable by more agonist, is false for this class and a reasoner must know where it fails [authoring judgment].

## 9. Failure and pathophysiology
Inverted escalation: raising the agonist increases the block, so the reasoning that works for competitive antagonism gives the wrong answer, and an agent that appears weak at rest can be a near-complete block under drive [S1, high]. Trapping: where the target closes around the bound antagonist, unblocking requires reactivation, so the effect can outlast exposure and cannot be reversed by withdrawal alone [S2, high]. Regime shift: the therapeutic argument depends on a difference between physiological and pathological activity, and that difference can vanish, after which the block is no longer selective for the pathological regime (A56) [S1, high]. Measurement failure: a potency measured at one stimulation frequency does not transfer to another, so a single value without an activity regime is not a quantity [S4, high].

## 10. Observables and measurement
Observables: the fraction of response blocked as a function of activation frequency or agonist exposure profile, and the rate at which block develops and resolves with activity. Procedure: paired stimulation protocols at several frequencies or agonist duty cycles, with onset and offset of block fitted per protocol; for channels, the classical readout is progressive reduction of successive responses in a train [S4, high] [S3, moderate]. Units: fraction blocked dimensionless, rates in reciprocal seconds, frequency in hertz. Limits: the measurement is protocol-defined, values are not comparable across protocols, and resting-state affinity estimates understate block under activity, often by a large factor [S4, high].

## 11. Temporal behaviour
Onset is activity-paced rather than concentration-paced: block accumulates over successive activations, so its time course is counted in activations rather than in minutes, and at low activity it may never develop. Offset is the same in reverse and, where the antagonist is trapped, requires reactivation, giving the paradox that recovery may be faster under activity than at rest [S2, high] [S4, high]. This is the clearest case in the module of a pharmacodynamic time course that is not a function of exposure at all.

## 12. Clinical reasoning use
Question: does this block spare normal function while suppressing pathological over-activity, and what happens if activity rises further? The class answers both, and the second answer is the opposite of the competitive one. The error from ignoring it is to apply surmountability reasoning: to predict that higher agonist drive will overcome the block when it will deepen it, or to expect withdrawal of the agent to restore function when restoration requires reactivation [S1, high] [S2, high].

## 13. Intervention and pharmacological evidence
The mechanistic argument that an uncompetitive, fast-unblocking, moderate-affinity channel blocker can suppress pathological over-activation while leaving phasic physiological signalling largely intact is the standing rationale for this mode of action, and it is stated as mechanism in the review literature rather than established by a single trial [Evidence: mechanistic] [S1, high] [S2, high]. The clinical use of use-dependent sodium-channel block to act preferentially at high rates is longer-standing and rests on both mechanism and clinical practice [Evidence: mechanistic] [S3, moderate]; the limits of class I antiarrhythmic use in structural heart disease, by contrast, rest on trial evidence outside this record's scope and are not restated here [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
An activity-dependent circuit breaker that throttles only pathways that are already active: a rate limiter or guard that attaches to a request path when it is in use, so that quiet paths are unaffected and heavily used paths are progressively restricted, with release conditional on the path being exercised again. The transferable property is the inversion of the usual contention logic, since more load produces more restriction rather than less. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Let the target cycle between resting R, activated R* (agonist-bound and open) and blocked R*B. The antagonist binds only R*, so d[R*B]/dt = kon·[B]·[R*] - koff·[R*B], and the steady-state blocked fraction rises with the fraction of time the target spends activated, p_open([A]), giving f_block = p_open·[B]/K_block / (1 + p_open·[B]/K_block) to first order. Consequently the apparent potency of the antagonist increases with agonist concentration or activation frequency, the opposite of the competitive DR = 1 + [B]/K_B, in which block falls as agonist concentration rises. In the trapped case, unblocking requires the channel to reopen, so the effective offset rate is koff conditioned on reactivation, and recovery at zero activity tends to zero [S1, high] [S4, high] [S6, high] [authoring judgment].

## 16. Parameters and ranges
- fraction of the response blocked at the declared activity regime | f_block | 0 to 1; rises with activation frequency or agonist concentration, unlike competitive block | dimensionless | [S4, high]
- apparent blocking constant at a stated activity regime | K_block | protocol-specific; not comparable across stimulation protocols | mol/L | [S4, high]
- dose ratio, the competitive statistic whose behaviour this class inverts | DR | not applicable; block grows rather than falls with agonist concentration | dimensionless | [S6, high]
- agonist dissociation constant at the orthosteric site, which this antagonism does not contest | K_D | per agonist-target pair, in concentration units | mol/L | [S6, high]
- maximal agonist effect, which this antagonism depresses in an activity-dependent way | E_max | reduced in proportion to the activity regime, so a single value cannot be quoted without one | response units of the declared measure | [S4, high]
- dissociation rate constant from the activated target, conditioned on reactivation when the antagonist is trapped | koff | pair-specific; fast unblocking is the property credited with clinical tolerability in this mode | per second | [S2, high]
- target residence time in the blocked state, the reciprocal of that rate | t_res | 1/koff, with the caveat that functional recovery also requires reactivation | s | [S7, high]

## 17. Computational realization
An `UncompetitiveAntagonism` record `{antagonist_ref, agonist_ref, target_ref, site_state, activity_regime, K_block, trapping, response_measure, system_ref}` evaluated inside a state-dependent occupancy model rather than an equilibrium one. RT04 (type and unit checker) keeps the blocked fraction dimensionless and requires an activity regime with every blocking constant (A34); RT05 (semantic validator) refuses to compute a Schild dose ratio for this class, refuses a potency value with no activity regime, and refuses to apply a value measured at one protocol to another; RT07 (plan composer) predicts deeper block under rising drive and refuses to propose agonist escalation as a way to surmount it; RT09 (assurance kernel) treats a trapped block as a reversibility limitation when weighing high-consequence action (A17 for the activation precondition); RT11 (monitor) expects block to track activity rather than exposure and does not read that as a dosing error. [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class matters most to P007 ActionAdmissible, because the admissible response to deepening block is not agonist escalation; to P018 MechanismMatched, where the match is to an over-activation mechanism rather than to a target alone, which is what BCSOR:126 records; and to P017 ReassessmentRequired, since an effect that grows without any change in dosing is a reassessment trigger rather than an error [S8, high].

## 19. Executable check
`uncompetitive_antagonism_valid(record)` requires the antagonist, agonist, target, the activated site state, an activity regime, the blocking constant at that regime, the trapping flag, the response measure and the system. It refuses a record with no activity regime; refuses to compute or report a Schild dose ratio; refuses to predict that raising agonist exposure will surmount the block; and refuses to estimate offset from exposure decay alone when trapping is declared.

## 20. Falsifier
If an antagonist said to act uncompetitively produced its full block after pre-incubation with no agonist present and no target activation, the activation requirement in the definition would be false for that pair and the mechanism would be allosteric or non-competitive. At class level: if block never deepened with activation frequency or agonist concentration in any preparation, the use-dependence the class asserts would be unsupported.

## 21. Competency questions
- Will this block spare normal activity while suppressing pathological over-activity in this tissue?
- If drive rises, does the block weaken or deepen?
- When the agent is withdrawn, does function recover at rest, or only once the target is active again?

## 22. Axiom bindings
- A01 Contextualized identity: the relation inherits the activity regime, system and response measure it was characterised in.
- A17 Precondition enforcement: prior target activation is a mandatory precondition for the block, not a modifier of its size.
- A34 Semantic determinacy: a blocking constant needs a declared activity regime and value domain to be comparable or computable.
- A56 Regime awareness: the therapeutic selectivity of the class depends on a difference between physiological and pathological activity regimes, and the model must not assume that difference persists.

## 23. Source register
- S1: Lipton SA, 2006, Paradigm shift in neuroprotection by NMDA receptor blockade: memantine and beyond, Nature Reviews Drug Discovery 5(2):160 to 170; cited for uncompetitive open-channel block, use dependence and the fast-off, moderate-affinity argument.
- S2: Johnson JW and Kotermanski SE, 2006, Mechanism of action of memantine, Current Opinion in Pharmacology 6(1):61 to 67; cited for trapping, unblocking kinetics and state dependence; pages not independently verified.
- S3: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; chapters on local anaesthetics and on antiarrhythmic drugs (edition and page to confirm); not opened in this session, graded moderate.
- S4: Hille B, 2001, Ion Channels of Excitable Membranes, 3rd edition, Sinauer; chapters on state-dependent block and use dependence (page to confirm); not opened in this session.
- S5: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapter on the heart and antiarrhythmic agents, including the limits of class I agents after myocardial infarction (chapter and page to confirm); not opened in this session, graded moderate.
- S6: Arunlakshana O and Schild HO, 1959, Some quantitative uses of drug antagonists, British Journal of Pharmacology and Chemotherapy 14(1):48 to 58; cited for the competitive statistic this class inverts.
- S7: Copeland RA, Pompliano DL and Meek TD, 2006, Drug-target residence time and its implications for lead optimization, Nature Reviews Drug Discovery 5(9):730 to 739.
- S8: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: the definition says "requiring prior agonist activation", which excludes the voltage-activated case, where depolarisation rather than an agonist opens the target, although local anaesthetic and antiarrhythmic use-dependent block is the largest clinical instance of the same mechanism; the record treats activation as the general condition and notes that the definition's wording is narrower than its own examples require. Second finding: the term "uncompetitive" is used in enzymology for an inhibitor binding only the enzyme-substrate complex, which is the same formal idea but a different field's usage, and nothing in the release distinguishes them; a reader coming from enzyme kinetics will find the receptor usage familiar but the examples unexpected. Third: potency in this class is protocol-defined, and the release has no class for an activity or stimulation regime, so it lives here as a required attribute; without it, stored blocking constants are not comparable. Fourth: BCSOR:045 requires prior completion of is used for the activation precondition, which is a reasonable fit for a relation whose declared use is intervention sequencing, but there is no relation expressing "binds only the activated state", so the state dependence that defines the class is carried in the attributes and in field 6 rather than in any link.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
