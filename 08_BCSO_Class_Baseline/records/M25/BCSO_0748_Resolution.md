---
id: BCSO:0748
label: Resolution
module: M25
parent: BCSO:0014
constraints: A02, A05, A21, A32
predicates: none
links:
  - BCSOR:111 BCSO:0295 | inhibits: resolution terminates the defense mechanism's effector action
  - BCSOR:018 BCSO:0746 | constrained by: resolution failure is what lets defense-induced damage accumulate
  - BCSOR:044 BCSO:0747 | precedes: resolution clears the site before and during repair
  - BCSOR:026 BCSO:0633 | mediated by: resolution is driven by its own signalling, not by the passive decay of the defense signal
  - BCSOR:105 BCSO:0296 | triggered by: successful containment of the threat is what starts resolution
  - BCSOR:111 BCSO:0089 | inhibits: resolution prevents an acute response from becoming a chronic one
---
# BCSO:0748 Resolution

## 1. Identity
ID BCSO:0748, label Resolution, module M25 Defense, Immunity & Repair, parent BCSO:0014 Process (RC-3.0 draft addition, Tier 1).
Definition: "Active, regulated process that terminates a defense response, removes effectors and debris and returns the site toward homeostasis."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process, and specifically an active one: the definition's force is that switching off is itself programmed, not the absence of a process. Parent Process BCSO:0014 fits. [authoring judgment]

## 3. Scope and distinctions
An instance terminates a specific defense response at a specific site: neutrophil apoptosis and efferocytosis by macrophages with a switch to a pro-resolving phenotype after bacterial clearance, the contraction of an expanded effector lymphocyte population after an infection is cleared, the lysis and clearance of a clot once vessel integrity is restored.
- Repair BCSO:0747: rebuilds structure. Resolution clears the response. A site can be resolved and unrepaired, or repairing under unresolved inflammation, which is how fibrosis arises [S2, high].
- Recovery process BCSO:0157: restores function. Resolution removes the response that was impairing it.
- Containment BCSO:0296: holds the threat. Resolution is what follows successful containment.
- Stabilized state BCSO:0156: arrest of deterioration, which may occur with the response still fully active.
- Remission BCSO:0158: a clinical state of absent disease activity; resolution is the mechanism at the site.
- Passive decay of a signal is not resolution: the test is whether blocking the pro-resolving programme prolongs the response.

## 4. Necessary conditions
- An active defense response to terminate.
- A regulated termination programme with its own mediators and effectors, not merely the withdrawal of the activating signal.
- Clearance of effectors and debris from the site, returning it toward its prior state.

## 5. Required attributes
- `defense_response_ref`, `site_ref`, `trigger` (what indicated containment), `mediators`.
- `completeness` measure, `duration`, `outcome` (resolved, incomplete, failed to chronic), `time` (A02).

## 6. Connections
- is_a BCSO:0014 Process.
- inhibits (BCSOR:111) BCSO:0295 Defense mechanism: resolution is the programmed termination of the defense's effector action.
- constrained by (BCSOR:018) BCSO:0746 Defense-induced damage: read as the limit resolution sets, failure of resolution is what lets self-damage accumulate.
- precedes (BCSOR:044) BCSO:0747 Repair: clearance of debris and effectors precedes and overlaps structural repair, and repair under unresolved inflammation yields fibrosis.
- mediated by (BCSOR:026) BCSO:0633 Modulatory signal: specialized pro-resolving mediators and the macrophage phenotype switch are signalling-driven, which is what makes termination active.
- triggered by (BCSOR:105) BCSO:0296 Containment: successful containment of the threat is the normal trigger.
- inhibits (BCSOR:111) BCSO:0089 Chronic failure: resolution is what prevents an acute response becoming a chronic one.

## 7. Domain profile bindings
Not warranted: resolution is a mechanism-level process with no clinical code of its own; profiles bind the states it produces or fails to produce, such as resolved pneumonia or chronic inflammation.

## 8. Physiological exemplar
In acute bacterial inflammation, neutrophil recruitment stops, recruited neutrophils undergo apoptosis, macrophages clear them by efferocytosis and switch to a reparative phenotype, and lipid mediator classes switch from prostaglandins and leukotrienes to lipoxins, resolvins and protectins: an active biosynthetic programme, not a fading of the initiating signal [S1, high] [S2, high]. In the haemorrhage case, the clot that saved the patient must itself be resolved: fibrinolysis removes it once the vessel is repaired, and the balance between clot stabilization and lysis is exactly what tranexamic acid shifts [S3, high] [authoring judgment].

## 9. Failure and pathophysiology
Failed resolution gives persistent inflammation, which is the route to chronicity and to fibrosis, and in the acute setting is a major contributor to defense-induced damage: the effectors stay after the threat has gone [S2, high] [S4, moderate]. Resolution that is too early or too aggressive leaves the threat uncontained, which is the mirror failure and the one A32 ranks as more dangerous. In trauma, both directions appear: hyperfibrinolysis dissolves clot that is still needed, and fibrinolysis shutdown leaves clot that should be cleared [S5, moderate].

## 10. Observables and measurement
Resolution is observed indirectly: falling inflammatory markers (C-reactive protein mg/L, procalcitonin micrograms/L), normalizing temperature and white cell count, imaging clearance, and in research the lipid mediator profile and the resolution interval [S2, high] [S6, moderate]. Falling markers are consistent with resolution and also with immunosuppression or with a failing response, so they do not identify the process (A03). [authoring judgment]

## 11. Temporal behaviour
In experimental acute inflammation the resolution interval, from peak to half-maximal neutrophil clearance, is measured in hours; clinical resolution of an inflammatory episode takes days to weeks; failed resolution produces a chronic state lasting months [S2, high]. Fibrinolytic clearance of a clot proceeds over days as repair progresses [S3, high].

## 12. Clinical reasoning use
Question: has the response switched off, and if not, is the threat still present or has resolution failed? Ignoring the class makes "the infection is treated but the patient is still inflamed" unrepresentable, and leads either to repeating antimicrobial escalation against a cleared threat or to suppressing a response that is still needed [S4, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Resolution is a pharmacological target in principle and barely one in practice. Aspirin triggers the formation of aspirin-triggered lipoxins and resolvins, the best-characterized pro-resolving action of an established drug [Evidence: mechanistic] [S2, high]. Glucocorticoids suppress inflammation and also promote efferocytosis, so their effect on resolution is not simply suppression [Evidence: mechanistic] [S7, moderate]. No specialized pro-resolving mediator is approved for clinical use, so pro-resolving therapy remains investigational [Evidence: expert consensus] [S2, moderate]. On the fibrinolytic side, tranexamic acid inhibits resolution of clot and reduces death from bleeding when given within three hours of trauma [Evidence: RCT] [S8, high].

## 14. Non-biological realization
Incident de-escalation: an automated response that stands down once the threat is cleared, removing the emergency rules it installed, draining the quarantine and restoring normal routing, as a scripted procedure rather than a timeout [authoring judgment]. Mapping kind: functional; TM0. The counterpart is honest about the main point, that standing down is itself an engineered procedure which can fail and leave the emergency configuration in place, and it does not carry debris clearance, which has no close analogue beyond log and quarantine cleanup.

## 15. Mathematical representation
With effector population E, the response is R(t) and resolution is an active decay term: dE/dt = r(T)·E − c(P)·E, where r depends on threat load T and c on the pro-resolving programme P, with P itself induced by effector accumulation and by threat clearance. Resolution occurs when c(P) > r(T); the resolution interval is R_i = t(E = E_max/2, falling) − t(E = E_max). Passive decay is the special case P = 0, which predicts a much longer interval than is observed [S2, high].

## 16. Parameters and ranges
- experimental resolution interval, peak to half-maximal effector clearance | R_i | hours | h | [S2, high]
- clinical resolution of an acute inflammatory episode | t_resolve | days to weeks | days | [S2, moderate]
- tranexamic acid window within which it reduces death from bleeding | t_TXA | within 3 | h from injury | [S8, high]
- tranexamic acid loading and maintenance dose | D_TXA | 1 g over 10 min then 1 g over 8 h | g | [S8, high]
- condition for resolution in the effector balance | c(P) > r(T) | clearance rate exceeds recruitment rate | 1/h | [authoring judgment]

## 17. Computational realization
A `Resolution` process record `{defense_response, site, trigger, mediators, completeness, outcome, interval}`. RT05 refuses to infer resolution from falling markers alone, and refuses a resolution claim while the threat is recorded as uncontained; RT09 gates any action that terminates a defense on containment evidence (A32); RT11 monitors the response after threat clearance, so persistence is detected as failed resolution rather than as a new threat; RT06 keeps the threat series and the response series separately, which is what makes the distinction computable at all. [authoring judgment]

## 18. Predicate roles
No predicate names Resolution in its source basis. Unresolved defense is one of the reasons P009 Recovered is false despite threat clearance, and a persisting response after containment is a standing P010 ApparentRecovery case; terminating a defense is a consequence-bearing action, so P007 ActionAdmissible and P016 SafeAbstentionRequired apply when containment is UNKNOWN [S9, high]. [authoring judgment]

## 19. Executable check
`validate_resolution(r)` refuses a resolution claim with no containment evidence for the threat, refuses to infer resolution from falling inflammatory markers alone, refuses to mark resolution complete while effectors or debris remain by the declared measure, and returns unknown rather than resolved when the threat state is unknown (A12).

## 20. Falsifier
If blocking the pro-resolving programme (for example by preventing efferocytosis or lipid-mediator class switching) left the time course of effector clearance unchanged, then termination at that site is passive decay and not the active process this class asserts.

## 21. Competency questions
- Has the defense response been terminated, and was the termination active or passive?
- If the response persists, is the threat still there or has resolution failed?
- Is it safe to switch the response off now?

## 22. Axiom bindings
- A02 State-time binding: the resolution interval needs time-indexed response measures.
- A05 Action is not success: a pro-resolving action occurring does not entail the response terminated.
- A21 Adverse response monitoring: resolution is monitored alongside threat control, since each can fail while the other succeeds.
- A32 Safety priority: terminating a defense is gated on containment, because premature resolution releases the threat.

## 23. Source register
- S1: Serhan CN, 2014, Pro-resolving lipid mediators are leads for resolution physiology, Nature 510(7503):92 to 101.
- S2: Serhan CN and Savill J, 2005, Resolution of inflammation: the beginning programs the end, Nature Immunology 6(12):1191 to 1197.
- S3: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; haemostasis and blood coagulation chapter; edition and page to confirm.
- S4: Nathan C and Ding A, 2010, Nonresolving inflammation, Cell 140(6):871 to 882.
- S5: Moore HB et al., 2014, Hyperfibrinolysis, physiologic fibrinolysis, and fibrinolysis shutdown: the spectrum of postinjury fibrinolysis and relevance to antifibrinolytic therapy, Journal of Trauma and Acute Care Surgery 77(6):811 to 817.
- S6: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S7: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenocortical steroids chapter; edition and page to confirm.
- S8: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32; and CRASH-2 collaborators, 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients, Lancet 377(9771):1096 to 1101.
- S9: BCSO-UBSRL RC-3.0 draft release, UBSRL_predicates_rc3.csv, P007, P009, P010 and P016.

## 24. Known gaps and limitations
The label "Resolution" is a homonym with the measurement sense (temporal and spatial resolution), which appears in other modules' prose and in Tier 2 signalling classes; the release does not disambiguate it, and a reader meeting the bare label in a graph will not know which is meant. The definition bundles three things that can dissociate: terminating the response, removing effectors, and clearing debris; a site can switch off recruitment while debris persists, and no attribute in the release separates them. Linking the failure direction requires BCSOR:018 constrained by pointed at Defense-induced damage, which reads oddly: the honest statement is that failed resolution causes that damage, and no relation expresses "failure of X causes Y".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
