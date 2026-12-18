---
id: BCSO:0625
label: Release profile
module: M21
parent: BCSO:0022
constraints: A02, A45, A43
predicates: none
links:
  - BCSOR:103 BCSO:0593 | is about: describes how a delivery formulation or depot releases the agent over time
  - BCSOR:025 BCSO:0584 | contributes to: release sets the input rate to absorption and can be rate-limiting (flip-flop kinetics)
  - BCSOR:025 BCSO:0621 | contributes to: slower release lowers and delays the peak and reduces peak-trough fluctuation
  - BCSOR:077 BCSO:0240 | the quantity kind is release rate (amount per time) or cumulative fraction released over time
---
# BCSO:0625 Release profile

## 1. Identity
ID BCSO:0625, label Release profile, module M21 Pharmacokinetics & Exposure, parent BCSO:0022 Trajectory (RC-3.0 Tier 3 addition).
Definition: "Time-course of the rate at which an agent becomes available for absorption from its formulation or depot."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity describing a time course (a function of time). Parent Trajectory fits as an ordered path over time, though the path is of release rate rather than of system states (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is the release time course of one formulation under declared conditions: metoprolol succinate extended release, near-constant release over about 20 hours [S2, moderate].
- Delivery formulation BCSO:0593: the specification; the release profile is its behaviour over time.
- Absorption BCSO:0584: transfer after release; when release is slower than absorption, release is rate-limiting.
- Administration event BCSO:0575: the act; a depot releases long after the act.
- IV infusion: input rate set by the pump, not released from a formulation; outside the definition. [authoring judgment]

## 4. Necessary conditions
- A formulation or depot that holds the agent.
- A declared rate (or cumulative fraction) of availability over time.

## 5. Required attributes
- `formulation_ref`, `profile_type` (immediate, delayed, extended, pulsatile, depot), `rate_function` or `dissolution_data`, `conditions` (in vitro medium, in vivo, fed or fasted), `duration`.

## 6. Connections
- is_a BCSO:0022 Trajectory (parent).
- is about (BCSOR:103) BCSO:0593 Delivery formulation.
- contributes to (BCSOR:025) BCSO:0584 Absorption and (BCSOR:025) BCSO:0621 Peak exposure.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind.

## 7. Domain profile bindings
In a pharmacopoeial profile, in vitro release is characterized by dissolution testing under USP general chapter <711> Dissolution [S3, moderate].

## 8. Physiological exemplar
Metoprolol succinate extended-release tablets give more even plasma concentrations over 24 hours than immediate-release tartrate, allowing once-daily dosing [S2, moderate]. For a chronically beta-blocked patient arriving in shock, an extended-release product keeps beta-blockade in place for many hours after the last dose, prolonging masking of tachycardia [authoring judgment].

## 9. Failure and pathophysiology
Dose dumping (rapid release of an extended-release dose, for example with crushing or alcohol for some products) produces toxic peaks. Gut hypoperfusion or ileus in shock makes oral release and absorption unpredictable. [S1, high] [authoring judgment]

## 10. Observables and measurement
In vitro dissolution profiles; in vivo by deconvolution of concentration-time data [S1, high] [S3, moderate].

## 11. Temporal behaviour
Immediate release over minutes to an hour; extended release over many hours; depots over weeks [S1, high].

## 12. Clinical reasoning use
Question: how long will exposure from this dose continue, and how high will it peak? Ignoring release type misjudges offset after stopping and peak toxicity. [authoring judgment]

## 13. Intervention and pharmacological evidence
Extended-release formulations are used to reduce dosing frequency and fluctuation; product labels warn against crushing many of them [Evidence: guideline] [S2, moderate].

## 14. Non-biological realization
Rate-limited or staged rollout of an update: the fraction of traffic receiving a new version over time. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Release rate r(t), cumulative fraction released Fr(t) = integral of r from 0 to t divided by dose. Zero-order release r(t) = constant; first-order r(t) = k_r·A_f·exp(−k_r·t). Flip-flop when k_r is less than ke: the terminal slope reflects release, not elimination. [S1, high]

## 16. Parameters and ranges
- release rate function | r_rel | formulation-specific | mg/h | [S1, high]
- first-order release rate constant | k_r | formulation-specific | 1/h | [S1, high]

## 17. Computational realization
A `ReleaseProfile{formulation, type, function, conditions}` used as the input function of a disposition model. RT07 predicts peaks and offset; RT05 refuses substitution of an immediate-release for an extended-release model and refuses use under conditions not declared (A45). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It informs P007 ActionAdmissible when switching between release types. [authoring judgment]

## 19. Executable check
`input_rate(profile, t)` returns release rate. It refuses t outside the declared duration, refuses profiles without conditions, and refuses treating an IV infusion as a release profile.

## 20. Falsifier
If extended-release and immediate-release metoprolol at equal daily doses produced the same peak-trough fluctuation at steady state, the claimed difference in release profile would not be pharmacokinetically meaningful.

## 21. Competency questions
- What type of release does this formulation have, and over what time?
- Is the terminal slope reflecting release rather than elimination?

## 22. Axiom bindings
- A02 State-time binding: the profile is indexed by time from administration.
- A45 Reference contextuality: in vitro or in vivo conditions declared.
- A43 Unit compatibility: release rate units match the model's amount units.

## 23. Source register
- S1: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S2: TOPROL-XL (metoprolol succinate) extended-release tablets, US prescribing information, clinical pharmacology (manufacturer and revision to confirm).
- S3: United States Pharmacopeia, general chapter <711> Dissolution (edition to confirm).

## 24. Known gaps and limitations
Release finding: the parent Trajectory is "an ordered sequence or continuous path of system states"; a release profile is a time function of an input rate from a formulation, not a sequence of system states. A parent such as a time-course specification under Information content entity would fit better. The record excludes IV infusion, although clinicians speak of an infusion's "input profile"; Dosing regimen (BCSO:0402) covers that.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
