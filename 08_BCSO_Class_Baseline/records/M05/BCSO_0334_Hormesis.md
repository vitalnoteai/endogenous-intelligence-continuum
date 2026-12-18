---
id: BCSO:0334
label: Hormesis
module: M05
parent: BCSO:0547
constraints: A31, A42, A45, A56
predicates: none
links:
  - BCSOR:026 BCSO:0063 | mediated by: the low-dose stimulation is carried by the adaptive stress response the small dose provokes
  - BCSOR:025 BCSO:0336 | contributes to: hormesis is the dose-response shape that preconditioning exploits
  - BCSOR:066 BCSO:0213 | has boundary condition: the stimulatory zone is narrow, endpoint-specific and must be declared with the curve
  - BCSOR:032 BCSO:0104 | has uncertainty: the low-dose stimulation is small and frequently inside measurement noise
  - BCSOR:027 BCSO:0062 | moderated by: which stressor is applied decides whether a low dose stimulates at all
---
# BCSO:0334 Hormesis

## 1. Identity
ID BCSO:0334, label Hormesis, module M05 Stress, Adaptation & Compensation, release parent BCSO:0547 Non-monotonic dose-response, tier 2.
Release definition (RC-3.0 draft): "A biphasic dose-response in which low doses of an agent stimulate and high doses inhibit a function, with modest low-dose stimulation (Calabrese)."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a dose-response relationship of a particular shape, inheriting from Non-monotonic dose-response BCSO:0547. Hormesis is a property of a curve for one agent, one endpoint and one system, not a property of the agent; "X is hormetic" without an endpoint is not a claim that can be checked. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent or stressor, the system, the endpoint, the dose range examined on both sides of the turning point, the magnitude of the low-dose stimulation and the high-dose inhibition. Instances: brief sublethal ischaemia improving later tolerance of ischaemia; exercise and heat as stressors that improve the function they transiently impair; low-dose radiation or toxicant exposures reported to raise growth or longevity endpoints in model organisms.
- Non-monotonic dose-response BCSO:0547: the parent, covering any sign change of slope. Hormesis is the specific low-stimulate, high-inhibit orientation with a modest stimulatory amplitude, and that amplitude bound is what makes the claim testable.
- Inverted-U modulation BCSO:0644 (M22): the neuromodulatory case, where an endogenous modulator has an optimum. Hormesis as defined here is about an exogenous or stressor dose and works through an adaptive response, which is the separating test.
- Preconditioning BCSO:0336: a process in which a prior sub-damaging stressor raises later resistance. Hormesis is the dose-response description; preconditioning is the temporal protocol that uses it. A hormetic curve measured at one time point is not preconditioning.
- Adaptation BCSO:0064 and Stress response BCSO:0063: the mechanism that produces the stimulatory limb, not the shape itself.
- Therapeutic window BCSO:0152: an acceptability range over benefit and harm; hormesis puts an optimum inside it, so more is not better even below the toxic range.
- Saturation BCSO:0072: a ceiling, monotonic; the response to overshoot differs, with no cost on a plateau and a real cost beyond a hormetic peak.

## 4. Necessary conditions
- Doses measured on both sides of the turning point: with no observations above the optimum, the claim is a hypothesis.
- One endpoint held constant across the range, measured by one procedure (A42). A curve that turns because the endpoint changed is an artefact.
- A stimulatory limb above the unexposed control, distinguishable from noise, with its magnitude reported.
- A declared range and system, since the shape is relative to both (A31, A45).

## 5. Required attributes
- `agent_ref`, `system_ref`, `endpoint` with unit and procedure, `dose_levels[]` including a true zero control, `optimum_dose`, `max_stimulation` relative to control, `inhibition_threshold`, `replications`, `time_of_assessment`, `scale`.

## 6. Connections
- is_a BCSO:0547 Non-monotonic dose-response (release parent).
- mediated by (BCSOR:026) BCSO:0063 Stress response: the stimulatory limb is produced by the adaptive response the low dose provokes, not by the agent's direct action.
- contributes to (BCSOR:025) BCSO:0336 Preconditioning: the shape is what makes a conditioning protocol possible.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the stimulatory zone is narrow and endpoint-specific.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the stimulation is small, typically a modest percentage above control, so it is easy to over-read.
- moderated by (BCSOR:027) BCSO:0062 Stressor: the identity and mode of the stressor decides whether a stimulatory limb exists.
- Incoming: Preconditioning BCSO:0336 and Protective priming BCSO:0794 read this class; Non-monotonic dose-response BCSO:0547 names it as a subclass in its own record.

## 7. Domain profile bindings
Not warranted: hormesis is a dose-response shape used in toxicology and pharmacology with no clinical terminology code; profiles bind the agent, the dose and the endpoint, and the shape claim stays in the model layer.

## 8. Physiological exemplar
Ischaemic preconditioning is the clearest biomedical instance. Four 5-minute episodes of circumflex occlusion separated by 5 minutes of reperfusion, given before a 40-minute occlusion in dogs, reduced infarct size to about a quarter of that in control animals, so a small dose of the same insult protected against a large one [S1, high]. Extend the conditioning ischaemia and the protection is replaced by injury, which is the inhibitory limb. Exercise behaves the same way at the organism level: a training load transiently impairs the function it later improves, and excessive load produces overtraining instead [S2, moderate]. Calabrese and Baldwin's survey of the toxicological literature reports that where stimulatory limbs are found the maximum stimulation is usually modest, commonly of the order of 30 to 60 per cent above control, and occurs at doses just below the no-effect level, which is the quantitative content of the "modest" in the definition [S3, moderate].

## 9. Failure and pathophysiology
Three failures. First, over-reading noise: a small apparent stimulation in one experiment is weak evidence, and the modest amplitude makes false positives easy [S3, moderate]. Second, extrapolating across endpoints: a dose that stimulates one endpoint may damage another at the same time, so an organism-level benefit does not follow from a cellular one (A37 applies through M18) [authoring judgment]. Third, policy misuse: a hormetic claim for a toxicant has been used to argue for relaxing exposure limits, which requires that the stimulated endpoint be the one that matters and that it hold across the whole exposed population, including susceptible subgroups [S4, moderate].

## 10. Observables and measurement
The endpoint itself across a dose series, with a true unexposed control, enough dose levels below the no-effect level to resolve the stimulatory limb, and replication. The reported quantities are the maximum stimulatory response as a percentage of control, the dose at which it occurs relative to the no-observed-adverse-effect level, and the width of the stimulatory zone in dose units [S3, moderate]. Underpowered designs with a handful of high doses cannot detect the limb at all, which is why absence of evidence for hormesis in a standard toxicology design is not evidence of absence.

## 11. Temporal behaviour
Two time structures are involved and must not be conflated: the dose dimension of the curve, and the interval between exposure and assessment. The stimulatory limb is often transient, appearing in a window after exposure and then fading, as in the two windows of ischaemic preconditioning (early protection within minutes to 2 to 3 hours, a second window from about 24 hours lasting to around 72 hours) [S5, moderate]. A curve measured at one interval does not predict the curve at another, which is why time of assessment is a required attribute.

## 12. Clinical reasoning use
Question: is more of this intervention better, or is there an optimum below the maximum tolerated level? The error from ignoring the class is dose escalation past the optimum on the assumption of monotonic benefit, as with exercise prescription or inotropic support; the error from over-applying it is treating any small stimulation as a therapeutic opportunity [S2, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
The therapeutic use of hormesis is conditioning, and the clinical results are mixed: local ischaemic preconditioning has strong experimental support in animals [Evidence: mechanistic] [S1, high], while remote ischaemic preconditioning in cardiac surgery did not improve clinical outcomes in two large randomized trials [Evidence: RCT] [S6, high] [S7, high]. Exercise training improves functional capacity in heart failure with a dose-response that flattens and can reverse at very high loads [Evidence: RCT] [S2, moderate]. No pharmacological agent is licensed on a hormetic rationale, and the appropriate reading of the class in therapeutics is a warning against assuming monotonicity, not a basis for low-dose dosing [Evidence: expert consensus] [authoring judgment].

## 14. Non-biological realization
Mild noise, dropout or adversarial examples added during training improve robustness while large amounts degrade learning; a small amount of injected failure in chaos engineering strengthens a service, and too much is an outage. The low-dose benefit in both cases is produced by an adaptive response the perturbation provokes rather than by the perturbation itself, which is the mechanism-preserving part of the mapping. Mapping kind: mechanism-preserving for the adaptive-response structure; TM0. [authoring judgment]

## 15. Mathematical representation
A difference of two sigmoids on the same dose axis, one stimulatory with low EC50 and small amplitude, one inhibitory with higher EC50 and large amplitude:
E(D) = E_0 + A_s * D^n / (EC50_s^n + D^n) - A_i * D^m / (EC50_i^m + D^m), with A_s much smaller than A_i and EC50_s much smaller than EC50_i.
The optimum D* solves dE/dD = 0, the stimulatory zone is the interval where E(D) is above E_0, and the zero crossing above D* is the point beyond which the agent is net harmful for that endpoint. The "modest" amplitude in the definition is the statement that A_s / E_0 is small, of the order of tens of per cent, and the narrow zone is the statement that EC50_s and EC50_i are separated by only about an order of magnitude [S3, moderate].

## 16. Parameters and ranges
- maximum stimulatory response above control in surveyed hormetic datasets | A_s_rel | commonly about 30 to 60 | percent of control | [S3, moderate]
- typical width of the stimulatory zone below the no-effect level | W_zone | commonly within about one order of magnitude of dose | dimensionless (dose ratio) | [S3, moderate]
- classic ischaemic preconditioning protocol | P_IPC | four cycles of 5 minutes occlusion with 5 minutes reperfusion before the index ischaemia | min | [S1, high]
- infarct-size reduction with that protocol in the canine model | dIS | to about 25 per cent of control infarct size | percent of control | [S1, high]
- second window of protection after a conditioning stimulus | T_SWOP | about 24 to 72 | h | [S5, moderate]

## 17. Computational realization
A `HormeticCurve` record `{agent, system, endpoint, dose_levels with control, fitted A_s, EC50_s, A_i, EC50_i, optimum, stimulatory_zone, assessment_time, replications}`. RT05 (semantic validator) refuses to fit a monotonic model, or to apply a monotonic titration rule, where a hormetic curve is declared for the endpoint in use; RT07 (reasoning engine) returns the optimum rather than the maximum tolerated dose when the objective is the stimulated endpoint; RT11 (monitor) watches for the descending limb when a dose is escalated past the recorded optimum. [authoring judgment]

## 18. Predicate roles
No RC-3.0 predicate names this class. It conditions P007 ActionAdmissible where an escalation is proposed on a hormetic endpoint, since a higher dose can be inadmissible on efficacy grounds alone, not only on toxicity, and it bears on P017 ReassessmentRequired when a response falls as a dose rises. [authoring judgment]

## 19. Executable check
`validate_hormesis(curve)` refuses a hormetic claim with no unexposed control, refuses one with no dose level above the claimed optimum, refuses one whose stimulatory limb is within the reported measurement uncertainty, and refuses a curve assembled from different endpoints or assessment times. `recommend_dose(curve, objective)` returns the optimum and refuses to recommend above it for the stimulated endpoint.

## 20. Falsifier
If, with the endpoint, procedure and assessment time held constant and adequate replication, no dose below the no-effect level exceeded the unexposed control, the curve is not hormetic for that endpoint in that system. If the stimulatory limb persisted after the adaptive stress response named in field 8 was blocked, the mechanism attributed here is wrong.

## 21. Competency questions
- Is there an optimum dose for this endpoint below the maximum tolerated dose, and where is it?
- How large is the low-dose benefit relative to the measurement noise, and has it replicated?
- Does the stimulated endpoint matter clinically, and does the same dose harm another endpoint at the same time?

## 22. Axiom bindings
- A31 Boundary-condition obligation: the dose range, endpoint and assessment time over which the shape holds are declared with the claim.
- A42 Measurement determinacy: one endpoint and one procedure across the whole dose range, otherwise the turn is an artefact.
- A45 Reference contextuality: the stimulation is relative to a declared unexposed control in the same system and population.
- A56 Regime awareness: a monotonic model is not applied across a dose range in which the slope changes sign.

## 23. Source register
- S1: Murry CE, Jennings RB and Reimer KA, 1986, Preconditioning with ischemia: a delay of lethal cell injury in ischemic myocardium, Circulation 74(5):1124 to 1136.
- S2: O'Connor CM, Whellan DJ, Lee KL et al., 2009, Efficacy and safety of exercise training in patients with chronic heart failure (HF-ACTION), JAMA 301(14):1439 to 1450.
- S3: Calabrese EJ and Baldwin LA, 2002, Defining hormesis, Human and Experimental Toxicology 21(2):91 to 97.
- S4: Axelrod D, Burns K, Davis D and Von Larebeke N, 2004, "Hormesis": an inappropriate extrapolation from the specific to the universal, International Journal of Occupational and Environmental Health 10(3):335 to 339.
- S5: Hausenloy DJ and Yellon DM, 2016, Ischaemic conditioning and reperfusion injury, Nature Reviews Cardiology 13(4):193 to 209.
- S6: Hausenloy DJ, Candilio L, Evans R et al., 2015, Remote ischemic preconditioning and outcomes of cardiac surgery (ERICCA), New England Journal of Medicine 373(15):1408 to 1417.
- S7: Meybohm P, Bein B, Brosteanu O et al., 2015, A multicenter trial of remote ischemic preconditioning for heart surgery (RIPHeart), New England Journal of Medicine 373(15):1397 to 1407.

## 24. Known gaps and limitations
Release finding: the definition attributes the concept to Calabrese and carries his quantitative claim ("modest low-dose stimulation") inside the definition, which imports a contested empirical generalization into a class definition; the record keeps the amplitude as a parameter with a moderate grade rather than as a defining criterion, and a reviewer should consider removing the attribution from the definition. The parent Non-monotonic dose-response BCSO:0547 sits in M20 while this class sits in M05, so the same curve concept is split across modules by whether a stressor or a drug produced it; that is defensible but should be stated in the release notes. The class is also used in two senses in the literature, a dose-response shape and an adaptive-response phenomenon, and the definition chooses the first while the mechanism in field 8 belongs to the second. Wanted relation: an "optimum at" relation from a curve to a dose value; field 16 carries the optimum as a parameter instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
