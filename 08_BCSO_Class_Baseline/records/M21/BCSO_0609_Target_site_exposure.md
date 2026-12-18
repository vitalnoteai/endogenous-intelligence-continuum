---
id: BCSO:0609
label: Target-site exposure
module: M21
parent: BCSO:0579
constraints: A03, A02, A53, A39
predicates: none
links:
  - BCSOR:125 BCSO:0529 | exposure of: target-site exposure is the exposure of the pharmacological target at its own locus
  - BCSOR:101 BCSO:0596 | derived from: it is usually derived from an effect-compartment model rather than measured
  - BCSOR:025 BCSO:0520 | contributes to: target-site exposure, not plasma exposure, is the input to the concentration-response relationship
  - BCSOR:027 BCSO:0595 | moderated by: a distribution barrier moderates how much of the plasma exposure reaches the site
  - BCSOR:027 BCSO:0611 | moderated by: only the unbound fraction crosses into the biophase, so unbound fraction moderates it
  - BCSOR:071 BCSO:0227 | has latency: target-site exposure lags plasma exposure by the equilibration latency of the site
---
# BCSO:0609 Target-site exposure

## 1. Identity
ID BCSO:0609, label Target-site exposure, module M21 Pharmacokinetics & Exposure, release parent BCSO:0579 Exposure (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "Agent exposure at the locus where it engages its target, which may differ in level and timing from reference-compartment exposure."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An exposure: the contact between an agent and a declared site over an interval, characterised by concentration and time. Parent Exposure (BCSO:0579) fits; what the subtype adds is the locus, which makes the class a statement about where the number is referred to, not about its magnitude. [authoring judgment]

## 3. Scope and distinctions
An instance is the exposure of one agent at one declared site over one interval: unbound interstitial concentration at an infection site; brain extracellular concentration of a centrally acting agent; the concentration at vascular alpha-1 adrenoceptors during a pressor infusion.
- Exposure BCSO:0579 (parent): the general class, usually referred to the plasma reference compartment.
- Effect compartment BCSO:0596: the model construct whose concentration stands in for this exposure when it cannot be measured; the effect compartment is the representation, this class is what it represents.
- Exposure metric BCSO:0580: a summary quantity (AUC, Cmax) that can be computed for either plasma or target site; the site, not the metric, is what this class fixes.
- Unbound fraction BCSO:0611: a determinant, because only unbound agent crosses; the unbound plasma concentration is still a plasma quantity.
- Distribution BCSO:0594 and Distribution barrier BCSO:0595: the process and the interface that produce the difference.
- Cumulative exposure BCSO:0592: integrated over a long horizon, typically for a hazard rather than for a target.
- Boundary case: for an agent acting on an intravascular target, the target site is the reference compartment, and the class still applies with a declared difference of zero.

## 4. Necessary conditions
- A declared anatomical or compartmental locus, named as the place the target is.
- An agent exposure referred to that locus, in concentration and time, not to plasma.
- A declared basis: measured (tissue sampling, microdialysis, imaging) or modelled (effect compartment, physiologically based model); an assumed equality with plasma must be declared as an assumption, not left silent.

## 5. Required attributes
- `agent_ref`, `target_ref`, `site_ref`, `bound_or_unbound`, `metric` and `value`, `unit`, `interval`, `basis` (measured or modelled), `ke0` or partition coefficient, `plasma_reference_ref`, `time`.

## 6. Connections
- is_a BCSO:0579 Exposure (parent).
- exposure of (BCSOR:125) BCSO:0529 Pharmacological target: the target at its locus is what receives it.
- derived from (BCSOR:101) BCSO:0596 Effect compartment: the usual model source of the value.
- contributes to (BCSOR:025) BCSO:0520 Concentration-response relationship: the exposure the response is actually a function of.
- moderated by (BCSOR:027) BCSO:0595 Distribution barrier: permeability and efflux set the ratio to plasma.
- moderated by (BCSOR:027) BCSO:0611 Unbound fraction: only unbound agent crosses.
- has latency (BCSOR:071) BCSO:0227 Latency: the equilibration delay behind plasma.
- Incoming: BCSO:0594 Distribution contributes to it; BCSO:0596 Effect compartment has it.
- Wanted: BCSO:0627 Target-mediated disposition (Tier 3), where binding at the site changes the exposure itself.

## 7. Domain profile bindings
Not warranted: no clinical terminology codes a site-referred drug concentration, and the laboratory codes that exist name the specimen (plasma, cerebrospinal fluid) rather than the target locus the value is claimed for.

## 8. Physiological exemplar
Three regimes. The site is the blood itself: noradrenaline acts on alpha-1 and beta-1 adrenoceptors reached directly from plasma, so target-site and plasma exposure track each other within the circulation time, which is one reason a pressor can be titrated minute by minute to a mean arterial pressure target [S1, high] [S4, guideline reference] [authoring judgment]. The site is behind a barrier: at the blood-brain barrier, permeability and efflux transport set a brain-to-plasma ratio well below one for many agents, so plasma concentration overstates what the central target sees [S2, high]. The site is interstitial tissue: unbound interstitial concentrations measured by microdialysis at infection sites can differ substantially from plasma, especially in critical illness with oedema and altered perfusion, which is why plasma-based targets can be met while tissue targets are not [S3, moderate].

## 9. Failure and pathophysiology
The characteristic failure is a correct plasma level with a wrong effect. It arises when a barrier restricts entry (efflux at the blood-brain barrier), when perfusion to the site falls (the very hypoperfusion that defines shock reduces delivery to peripheral tissue while plasma concentrations are maintained), when oedema expands the interstitial space, or when a sequestered site (abscess, vegetation, biofilm) is reached only by diffusion [S3, moderate] [S2, high]. The symmetrical reasoning failure is to treat a model-derived biophase concentration as a measurement: an effect-compartment concentration is a fitted construct, and declaring it observed violates the separation of observation from state (A03) [authoring judgment].

## 10. Observables and measurement
Rarely measured directly. Microdialysis gives unbound interstitial concentrations in accessible tissue, with recovery calibration as the main source of error [S3, moderate]; imaging gives tissue total content; cerebrospinal fluid sampling is a surrogate, not the brain interstitium [S2, high]. Otherwise the value is inferred from an effect-compartment or physiologically based model fitted to plasma concentrations and effect, in which case the uncertainty belongs to the model (A39) [S5, high].

## 11. Temporal behaviour
Target-site exposure lags plasma, with the lag set by the equilibration rate constant ke0 (or by perfusion and permeability in a physiological model), and the lag produces hysteresis: the same plasma concentration corresponds to two different effects on the way up and on the way down [S5, high]. The lag is negligible for an intravascular target and minutes to hours for a tissue or central one. For agents titrated to effect, a lag longer than the titration interval causes over-shoot, because the operator keeps increasing the rate while the site is still filling [authoring judgment].

## 12. Clinical reasoning use
Question: is the number I am dosing against referred to the place the drug has to work? The error from ignoring the distinction is escalating a dose against a plasma target in a patient whose site exposure is restricted (or, when the site fills slowly, escalating faster than the site can follow). [authoring judgment] In the shock exemplar it supports a positive decision as well as a caution: because the pressor's target is intravascular and the lag is short, titration against an arterial pressure target is a sound control loop, which is not true of an agent whose target sits behind a barrier [S4, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Dosing to a site-referred pharmacodynamic target, rather than to plasma alone, is recommended where tissue penetration is the limiting factor, as in antimicrobial therapy of deep-seated infection [Evidence: expert consensus] [S3, moderate]. Titration of vasoactive infusions to a haemodynamic target is guideline practice and relies on the short equilibration between plasma and the vascular target [Evidence: guideline] [S4, moderate]. Effect-compartment modelling of hysteresis is established methodology [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
The activation level actually present at the layer where an input exerts its effect, as opposed to the level at the interface where it was injected: a prompt's token budget at the attention layer that uses it, or a configuration value as seen by the worker rather than as written in the file. The same two failures recur: a filter in between reduces what arrives, and a propagation delay means the operative value lags the written one. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
With an effect compartment: dC_e/dt = ke0·(C_p - C_e), so C_e is a first-order lagged version of plasma concentration with equilibration half-time ln2/ke0, and effect is modelled as E = E_max·C_e^h/(EC50^h + C_e^h). With a physiological representation: at steady state the unbound site concentration relates to unbound plasma by the partition and efflux terms, C_u,site = K_p,uu·C_u,plasma, where K_p,uu below 1 indicates net efflux. The exposure metric at the site is AUC_site = integral of C_site over the declared interval.

## 16. Parameters and ranges
- unbound partition coefficient between site and plasma | K_p_uu | agent- and site-specific, below 1 under net efflux | dimensionless | [S2, high]
- effect-site equilibration rate constant | ke0 | agent-specific | 1/min | [S5, high]
- effect-site equilibration half-time | t_half_ke0 | ln2/ke0 | min | [S5, high]
- mean arterial pressure target used to titrate a pressor in septic shock | MAP_target | 65 | mmHg | [S4, moderate]
- noradrenaline mean half-life, the plasma time scale the site follows | t_half_NE | about 2.4 | min | [S1, high]

## 17. Computational realization
An `Exposure{site_ref, bound_or_unbound, basis, value, interval}` whose site is mandatory and whose basis distinguishes measured from modelled. RT04 (type and unit checker) refuses comparison of a site exposure with a plasma target without a declared partition or equilibration term (A43 through the unit and reference check); RT05 (semantic validator) refuses a modelled site concentration presented as an observation (A03), refuses a site exposure with no declared locus, and flags a titration interval shorter than the declared equilibration half-time; RT07 (reasoning engine) computes the lag and the resulting hysteresis. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. It is where P017 ReassessmentRequired should look before nonresponse is accepted: the plasma exposure may be adequate while the site exposure is not, which leaves the mechanism attribution of P018 MechanismMatched intact. [authoring judgment]

## 19. Executable check
`site_exposure(agent, site, basis)` returns a site-referred exposure. It refuses an exposure with no declared locus, refuses to label a model-derived value as measured, refuses a comparison with a plasma-derived target without a declared partition coefficient or equilibration model, refuses an unbound site value compared with a total plasma value, and refuses a dose escalation proposed within one equilibration half-time of the previous change.

## 20. Falsifier
If, for an agent with a well-documented efflux-restricted barrier, the measured unbound concentration at the target site equalled the unbound plasma concentration at steady state, the class's claim that site exposure can differ in level from reference-compartment exposure would fail for that agent and site, and the barrier moderation in field 6 would be wrong.

## 21. Competency questions
- Is the exposure this decision rests on referred to plasma or to the target site, and how was it obtained?
- How far behind plasma does the site run, and is the titration interval longer than that lag?
- Could a barrier, hypoperfusion or sequestration make site exposure inadequate while plasma exposure is on target?

## 22. Axiom bindings
- A03 Observation-state separation: a modelled biophase concentration is not an observation of the site, and the record keeps them apart.
- A02 State-time binding: site exposure is time indexed and lags plasma, so the interval must travel with the value.
- A53 Scale binding: a tissue-average concentration and a concentration at the receptor's microenvironment are different scales and are not interchangeable.
- A39 Model-error allowance: partition coefficients and ke0 estimated in health are out of distribution in oedema, hypoperfusion and inflammation.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Hammarlund-Udenaes M, Friden M, Syvanen S and Gupta A, 2008, On the rate and extent of drug delivery to the brain, Pharmaceutical Research 25(8):1737 to 1750.
- S3: Joukhadar C and Muller M, 2005, Microdialysis: current applications in clinical pharmacokinetic studies and its potential role in the future, Clinical Pharmacokinetics 44(9):895 to 913.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143 (mean arterial pressure target recommendation).
- S5: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: the definition does not say whether the exposure is total or unbound at the site, yet the free-drug principle makes that the whole point of measuring at the site; the record adds a required `bound_or_unbound` attribute and refuses mixed comparisons in field 19. Release finding: Target-site exposure and Effect compartment BCSO:0596 are a representation pair with no relation to express it; BCSOR:101 derived from is used, which reads oddly because the real-world quantity is being derived from a model construct rather than the other way round. A "proxy for / represented by" relation, already wanted by BCSO:0596, would fix both records. BCSOR:126 counteracts was considered and not used: its domain is a mechanism of action, an intervention or an agent, and an exposure is none of these, although site exposure is exactly what determines whether a mechanism of action can counteract anything. No sourced ke0 value was available for the agents in the shared exemplar, so field 16 gives ke0 as a form row and keeps the numeric rows to values that are sourced. Wanted link: BCSOR:027 BCSO:0627 Target-mediated disposition, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
