---
id: BCSO:0336
label: Preconditioning
module: M05
parent: BCSO:0064
constraints: A19, A31, A36, A56
predicates: none
links:
  - BCSOR:019 BCSO:0062 | perturbed by: the conditioning stimulus is a deliberately sub-damaging stressor
  - BCSOR:026 BCSO:0063 | mediated by: protection is carried by the stress response the conditioning stimulus provokes
  - BCSOR:024 BCSO:0044 | causes: under the mechanistic model it raises robustness to a later, stronger insult
  - BCSOR:044 BCSO:0061 | precedes: the conditioning exposure precedes the index perturbation, which is what makes it conditioning
  - BCSOR:126 BCSO:0344 | counteracts: the protection is chosen against the reperfusion-injury mechanism of a later insult
  - BCSOR:064 BCSO:0794 | maps to: protective priming at population level is the same structure applied to exposure rather than to one system
---
# BCSO:0336 Preconditioning

## 1. Identity
ID BCSO:0336, label Preconditioning, module M05 Stress, Adaptation & Compensation, release parent BCSO:0064 Adaptation, tier 2.
Release definition (RC-3.0 draft): "A process in which prior exposure to a sub-damaging stressor increases resistance to a later, stronger stressor."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process, consistent with the parent Adaptation BCSO:0064: the conditioning exposure and the adaptive response it provokes, occurring over a definite interval before the index insult. The resulting raised resistance is a disposition and is held as Robustness BCSO:0044; the protocol that delivers the stimulus is an intervention and belongs in M09. [authoring judgment]

## 3. Scope and distinctions
An instance names the system, the conditioning stimulus (nature, intensity, number of cycles), the interval to the index insult, the index insult, the protected endpoint and the size of the protection. Instances: ischaemic preconditioning of myocardium; remote ischaemic conditioning by limb cuff inflation; hypoxic, thermal and exercise preconditioning; and, as a boundary case, immunological priming.
- Adaptation BCSO:0064: the parent; preconditioning is adaptation delivered deliberately and in advance.
- Hormesis BCSO:0334: the dose-response shape that makes it possible. Preconditioning adds the temporal structure, a prior exposure and a later insult, which the shape alone does not carry (A19 sequence semantics).
- Postconditioning and remote conditioning: variants by timing and site. Postconditioning follows the insult and is therefore not this class as defined, which requires prior exposure; remote conditioning is in the class, with the stimulus applied to another tissue.
- Protective priming BCSO:0794 (M26) and Defense memory BCSO:0757 (M25): the population and immune analogues, where the second exposure is to the same agent rather than to a stronger stressor.
- Reconditioning BCSO:0160: restoring capacity after loss, which is after the fact and a different thing.
- Tolerance BCSO:0076: reduced response to the agent itself. Preconditioning raises resistance to damage, often with no change in responsiveness, which is the separating test.

## 4. Necessary conditions
- A conditioning stimulus that is sub-damaging for the system: push it past that and the result is injury, which is the inhibitory limb of the underlying hormetic curve.
- Temporal priority, with a declared interval; the protection is window-dependent and an exposure outside the window is not conditioning for that insult (A19, A31).
- A later, stronger stressor of a declared kind: protection is not general, and conditioning against one insult may not protect against another.
- A measured improvement in a declared endpoint against an unconditioned control (A45 applies to that control).

## 5. Required attributes
- `system_ref`, `conditioning_stimulus` (type, intensity, cycles, duration), `interval_to_insult`, `index_insult` (type, severity), `protected_endpoint` with unit, `effect_size` against control, `window` (early, delayed), `scale` (cell, organ, organism), `time` (A02).

## 6. Connections
- is_a BCSO:0064 Adaptation (release parent).
- perturbed by (BCSOR:019) BCSO:0062 Stressor: the conditioning stimulus is a stressor applied on purpose and kept below the damage threshold.
- mediated by (BCSOR:026) BCSO:0063 Stress response: the protection is produced by the response, not by the stimulus itself, which is why blocking the response abolishes it.
- causes (BCSOR:024) BCSO:0044 Robustness: asserted under the mechanistic model in field 8 and bounded to the declared insult (A14).
- precedes (BCSOR:044) BCSO:0061 Perturbation: the sequence is definitional.
- counteracts (BCSOR:126) BCSO:0344 Restoration injury: the protective effect is chosen against the reperfusion-injury mechanism, which is the mechanism-to-action link the Tier 1 gate asked for.
- maps to (BCSOR:064) BCSO:0794 Protective priming: the population-level counterpart.
- Incoming: Hormesis BCSO:0334 contributes to this class; M09 intervention records that deliver a conditioning protocol target it.

## 7. Domain profile bindings
Not warranted: preconditioning is a mechanism and a protocol rather than a coded clinical finding; a profile binds the delivered protocol as a procedure and the protected endpoint through its own code, leaving the mechanism in the reasoning layer.

## 8. Physiological exemplar
Ischaemic preconditioning of the myocardium: four cycles of 5 minutes of circumflex occlusion with 5 minutes of reperfusion before a 40-minute index occlusion reduced infarct size to about a quarter of that in controls in the dog, with the same area at risk, which is the defining experiment [S1, high]. The mechanism involves release of adenosine, bradykinin and opioids acting on G protein-coupled receptors, kinase cascades (PI3K-Akt, ERK) converging on the mitochondrial permeability transition pore, and in the delayed window the synthesis of protective proteins; blocking these pathways abolishes the protection, which is how the mechanism is known rather than assumed [S2, high]. Protection has two windows: an early one within minutes lasting about 2 to 3 hours, and a delayed or second window from about 24 hours lasting to roughly 72 hours [S2, high]. Remote conditioning delivers the stimulus by limb cuff inflation, typically four cycles of 5 minutes at suprasystolic pressure, and reduces biomarker release in some trials [S3, moderate].

## 9. Failure and pathophysiology
The dominant finding is translational failure: strong and reproducible in animal models, weak or absent in large clinical trials. ERICCA and RIPHeart, two large randomized trials of remote ischaemic preconditioning in cardiac surgery, found no improvement in clinical outcomes [S4, high] [S5, high]. Candidate explanations include anaesthetic agents that are themselves conditioning (propofol may interfere, volatile agents may precondition), comorbidity and medication (sulfonylureas blocking K-ATP channels, and the confounding of diabetes), and a protection ceiling in already-protected myocardium [S2, high] [S6, moderate]. The reasoning failure is to carry an animal effect size into a clinical plan, and the reverse failure is to discard the mechanism because one delivery protocol failed.

## 10. Observables and measurement
Infarct size as a fraction of area at risk, by staining in the laboratory and by troponin or CK-MB release, late gadolinium enhancement on cardiac MRI, or imaging infarct size in patients; clinical endpoints are death, myocardial infarction, stroke and acute kidney injury [S4, high] [S5, high]. The measurement discipline is the control: the area at risk must be matched, since infarct size alone is uninterpretable, and the conditioning and index exposures must both be documented (A44).

## 11. Temporal behaviour
Two windows, early (minutes to about 2 to 3 hours) and delayed (from about 24 hours to roughly 72 hours), separated by a gap of reduced protection; the early window is mediated by post-translational signalling and the delayed window requires gene expression, which is why the gap exists [S2, high]. Outside the windows there is no protection, so the interval is not a tunable convenience but part of the claim (A31).

## 12. Clinical reasoning use
Question: can this system be made more resistant before a planned insult, and is the window compatible with the schedule? The error from ignoring the class is missing a cheap, low-risk protective option before elective ischaemia; the error from over-applying it is recommending a conditioning protocol as effective when the clinical trials are neutral, which is a maturity error rather than a mechanism error [S4, high] [S5, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Local ischaemic preconditioning reduces infarct size in animal models with large and reproducible effects [Evidence: mechanistic] [S1, high] [S2, high]. Remote ischaemic preconditioning in cardiac surgery did not improve clinical outcomes in ERICCA or RIPHeart [Evidence: RCT] [S4, high] [S5, high]. Pharmacological conditioning with volatile anaesthetics shows biomarker benefit in surgical cohorts without established clinical outcome benefit [Evidence: RCT] [S6, moderate]. The honest summary for a care plan is mechanistically well supported, clinically unproven in the settings tested [Evidence: expert consensus] [authoring judgment].

## 14. Non-biological realization
Adversarial training, red-teaming and chaos engineering: a bounded, deliberately sub-damaging perturbation applied before deployment so that the system withstands a larger one later. The window structure appears too, since a hardening that is not retained (a model that forgets, a configuration rolled back) protects only for an interval. Mapping kind: mechanism-preserving for the prior-exposure-raises-resistance structure; TM0. [authoring judgment]

## 15. Mathematical representation
Let D(S) be damage from an insult of severity S, and let the conditioning exposure at time -tau produce a protection factor p(tau) in (0, 1], so that conditioned damage is D_c(S) = p(tau) * D(S). The protocol is admissible when the conditioning severity S_c is below the damage threshold S_damage, so that D(S_c) is approximately zero, while p is well below 1. The window is the shape of p(tau): p is small (strong protection) for tau in the early window, returns towards 1 in the gap, falls again in the delayed window, and equals 1 outside. This separates two failure modes: S_c too high, which adds damage, and tau outside the window, which simply does nothing. The canine exemplar gives p of about 0.25 for infarct size at the early window [S1, high].

## 16. Parameters and ranges
- classic conditioning protocol in the canine model | P_IPC | four cycles of 5 minutes occlusion and 5 minutes reperfusion before the index ischaemia | min | [S1, high]
- protection factor for infarct size in that model | p_early | about 0.25 of control infarct size | fraction of control | [S1, high]
- duration of the early window of protection | T_early | about 2 to 3 | h | [S2, high]
- delayed window of protection | T_delayed | about 24 to 72 | h | [S2, high]
- remote conditioning stimulus used in cardiac surgery trials | P_RIPC | four cycles of 5 minutes upper-limb cuff inflation above systolic pressure with 5 minutes deflation | min | [S4, high]

## 17. Computational realization
A `Preconditioning` record `{system, stimulus, interval, index_insult, endpoint, effect_size, window, evidence_level}` attached to a care plan as a planned process with a timing constraint. RT05 (semantic validator) refuses a conditioning plan whose interval falls outside the declared window and refuses a conditioning intensity above the declared damage threshold; RT07 (reasoning engine) distinguishes mechanistic support from clinical-outcome support when ranking the option, so maturity is visible (A59); RT06 scheduling enforces the sequence constraint (A19). [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It is read by P012 MappingEntitled when an animal-model effect is carried to a human plan, which is exactly where this class's evidence breaks, and it supplies a candidate action to P018 MechanismMatched through the counteracts link to Restoration injury BCSO:0344. [authoring judgment]

## 19. Executable check
`validate_preconditioning(plan)` refuses a plan with no declared interval or window, refuses a conditioning intensity at or above the recorded damage threshold for the system, and refuses to claim protection against an insult class other than the one tested. `rank_option(plan)` refuses to present animal-model effect sizes as expected clinical effect and returns the clinical evidence level alongside.

## 20. Falsifier
If a conditioning stimulus delivered inside the declared window, at the declared intensity, produced no difference in the protected endpoint against matched unconditioned controls with equal insult severity, there is no preconditioning for that pair. If protection persisted after the mediating stress response was pharmacologically blocked, the mechanism in field 8 is wrong.

## 21. Competency questions
- Can this insult be anticipated, and is there a conditioning stimulus with a window that fits the schedule?
- Is the proposed conditioning intensity safely below the damage threshold for this system?
- Does the evidence for this protocol come from animal models, biomarkers or clinical outcomes?

## 22. Axiom bindings
- A19 Sequence semantics: the conditioning exposure must precede the index insult by a declared interval, and the sequence is part of the claim.
- A31 Boundary-condition obligation: the window, the insult class and the system are the declared limits of validity.
- A36 Reversibility awareness: protection decays, so a conditioning done outside the window confers nothing and must not be counted.
- A56 Regime awareness: the same stimulus protects below a threshold and damages above it, so no monotonic dose reasoning is admissible.

## 23. Source register
- S1: Murry CE, Jennings RB and Reimer KA, 1986, Preconditioning with ischemia: a delay of lethal cell injury in ischemic myocardium, Circulation 74(5):1124 to 1136.
- S2: Hausenloy DJ and Yellon DM, 2016, Ischaemic conditioning and reperfusion injury, Nature Reviews Cardiology 13(4):193 to 209.
- S3: Heusch G, Botker HE, Przyklenk K, Redington A and Yellon D, 2015, Remote ischemic conditioning, Journal of the American College of Cardiology 65(2):177 to 195.
- S4: Hausenloy DJ, Candilio L, Evans R et al., 2015, Remote ischemic preconditioning and outcomes of cardiac surgery (ERICCA), New England Journal of Medicine 373(15):1408 to 1417.
- S5: Meybohm P, Bein B, Brosteanu O et al., 2015, A multicenter trial of remote ischemic preconditioning for heart surgery (RIPHeart), New England Journal of Medicine 373(15):1397 to 1407.
- S6: Landoni G, Greco T, Biondi-Zoccai G et al., 2013, Anaesthetic drugs and survival: a Bayesian network meta-analysis of randomized trials in cardiac surgery, British Journal of Anaesthesia 111(6):886 to 896.

## 24. Known gaps and limitations
Release finding: the definition requires that the later stressor be "stronger", which excludes equal-severity conditioning and sits awkwardly with the immune and population analogues where the second exposure is the same agent; the record treats those as neighbours rather than instances, and a reviewer may prefer "a later stressor of the same or greater severity". The definition also carries no window term, although window dependence is the single most important operational fact about the class, so the record puts it in the required attributes and in the axiom bindings instead. Parent Adaptation BCSO:0064 is correct. The gap between mechanistic and clinical evidence is wide here and the record states it in field 13 rather than letting the mechanistic grade stand for the whole class; any runtime use should read the maturity level (A59) and not the mechanism alone.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
