---
id: BCSO:0602
label: Kinetic order
module: M21
parent: Information content entity
constraints: A31, A34, A43, A39
predicates: none
links:
  - BCSOR:103 BCSO:0597 | is about: the classification is about an elimination process, whose rate it declares first- or zero-order
  - BCSOR:103 BCSO:0584 | is about: the classification is about an input process, since absorption and infusion also have an order
  - BCSOR:103 BCSO:0578 | is about: the classification is about half-life, which is constant only under first-order kinetics
  - BCSOR:080 BCSO:0243 | kinetic order is a nominal measurement scale with a declared, closed value set
  - BCSOR:066 BCSO:0213 | the first-order declaration holds only as a boundary condition, below the concentration where the pathway saturates
---
# BCSO:0602 Kinetic order

## 1. Identity
ID BCSO:0602, label Kinetic order, module M21 Pharmacokinetics & Exposure, release parent Information content entity (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "Classification of an input or elimination rate as first-order (proportional to amount) or zero-order (constant, amount-independent)."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a classification applied to a process under a declared model, not a property of the molecule. The upper-level parent fits; the class is a label a modeller asserts, and the same agent can bear different orders in different concentration ranges. [authoring judgment]

## 3. Scope and distinctions
An instance is the order assigned to one rate process, for one agent, in one declared concentration range: first-order elimination of noradrenaline at therapeutic infusion rates; zero-order input during a constant-rate intravenous infusion; mixed-order elimination of phenytoin across its therapeutic range.
- Capacity-limited kinetics BCSO:0590: a child of this class, the saturable (mixed-order) case.
- Kinetic rate constant BCSO:0620 (Tier 3): the quantity a first-order declaration licenses; the order says whether such a constant exists.
- Clearance BCSO:0577: a single clearance value presupposes first-order elimination; the order is the presupposition, not the value.
- Elimination BCSO:0597 and Absorption BCSO:0584: the processes classified, not the classification.
- Measurement scale BCSO:0243: the general scale type; kinetic order is one nominal scale.
- Note the asymmetry the definition leaves implicit: a constant-rate infusion is a zero-order input by design, while zero-order elimination is a saturation finding.

## 4. Necessary conditions
- A named rate process (input or elimination) and the amount or concentration its rate is referred to.
- A declared concentration or amount range over which the classification is asserted.
- An empirical or mechanistic basis: concentration-time data, or saturation parameters, showing which dependence holds in that range.

## 5. Required attributes
- `process_ref`, `order` (first, zero, mixed), `range_declared` (concentration or amount interval), `agent_ref`, `model_ref`, `basis` (data or mechanism), `time`.

## 6. Connections
- is_a Information content entity (parent).
- is about (BCSOR:103) BCSO:0597 Elimination: the process most often classified.
- is about (BCSOR:103) BCSO:0584 Absorption: input processes carry an order too.
- is about (BCSOR:103) BCSO:0578 Elimination half-life: a constant half-life is a consequence of first-order kinetics, not a general fact.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: a nominal scale with a closed value set.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the first-order range ends where the pathway saturates.
- Incoming: BCSO:0590 Capacity-limited kinetics is a kind of kinetic order.
- Wanted: BCSO:0620 Kinetic rate constant (Tier 3).

## 7. Domain profile bindings
Not warranted: kinetic order is a modelling classification with no code in clinical terminologies, and pharmacometric software encodes it in model structure rather than in a vocabulary.

## 8. Physiological exemplar
Noradrenaline given by constant-rate infusion shows both orders at once: the input is zero-order (a fixed microgram per minute) while elimination is first-order, which is why the plasma concentration approaches a steady state at C_ss = R/CL rather than rising without limit [S1, high] [S4, high]. Ethanol and phenytoin are the standard zero-order and mixed-order elimination examples: phenytoin's apparent half-life lengthens as concentration rises because the metabolic pathway approaches saturation [S1, high] [S2, high].

## 9. Failure and pathophysiology
Reasoning fails when an order is carried outside its declared range. Treating a saturating pathway as first-order makes a small dose increase look safe when exposure rises disproportionately [S2, high]. Treating a first-order process as zero-order makes a drug look undiluted by its own concentration and over-predicts accumulation. Saturation can also be created by the patient rather than the dose: when a major pathway is inhibited or genetically poor, a spare pathway with low capacity can become the rate-determining one and push a previously linear agent into mixed order [S1, moderate].

## 10. Observables and measurement
Determined by dose or rate proportionality: give several dose levels or infusion rates and test whether AUC or steady-state concentration scales linearly; non-proportional rise indicates saturation [S1, high]. On a semi-logarithmic concentration-time plot a first-order phase is a straight line and a zero-order phase is curved (straight on linear axes) [S4, high].

## 11. Temporal behaviour
The classification itself is static for a declared range, but the order governing a patient's current state can change within hours as concentration crosses the saturation region, and over days as inhibition or induction change pathway capacity. Under zero-order elimination there is no constant half-life and no four-to-five half-life approach to steady state, so time to steady state becomes dose dependent. [authoring judgment]

## 12. Clinical reasoning use
Question: if I double the dose, does exposure double? Only under first-order kinetics. The error from ignoring the order is a dose increment that produces a disproportionate exposure rise, or a predicted washout time that is far too short for an agent eliminated at a fixed maximum rate. [authoring judgment]

## 13. Intervention and pharmacological evidence
Dose titration of agents with saturable elimination uses small increments near the top of the therapeutic range precisely because the order is mixed, a practice stated in labels and pharmacokinetics texts [Evidence: guideline] [S2, high] [S1, high]. The linearity of a new agent's exposure with dose is established in dose-proportionality studies [Evidence: mechanistic] [S1, high].

## 14. Non-biological realization
Proportional decay versus fixed-throughput eviction in a store: a cache that evicts a fixed fraction per sweep behaves first-order (an exponential decay with a constant half-life), while one that evicts a fixed number of items per second behaves zero-order, so backlog grows once arrivals exceed that rate. The practical consequence is the same as in pharmacology: under the fixed-rate regime, small increases in load produce disproportionate accumulation. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
First-order: dA/dt = -k·A, A(t) = A_0·e^(-k·t), half-life ln2/k, constant and dose-independent. Zero-order: dA/dt = -k_0, A(t) = A_0 - k_0·t, with time to eliminate proportional to the amount present and no constant half-life. Mixed (Michaelis-Menten): dA/dt = -Vmax·C/(Km + C), which reduces to first-order when C is much less than Km (apparent k = Vmax/(Km·V)) and to zero-order when C is much greater than Km (rate approaching Vmax). Zero-order input of rate R with first-order elimination gives C(t) = (R/CL)·(1 - e^(-k·t)).

## 16. Parameters and ranges
- order of elimination for noradrenaline at therapeutic infusion rates | order_NE | first-order (declared classification) | dimensionless | [S4, high]
- ratio of concentration to Michaelis constant below which first-order holds | C_over_Km_linear | below about 0.1 | dimensionless | [S1, moderate]
- ethanol adult elimination rate, a zero-order exemplar | k0_ethanol | about 10 to 20 | mg/dL per hour | [S3, moderate]
- phenytoin usual total serum target range, where order is mixed | C_target_phenytoin | 10 to 20 | mg/L | [S2, high]

## 17. Computational realization
An enumerated field on a process node, `order in {first, zero, mixed}`, with the declared range it holds over. RT04 (type and unit checker) refuses a rate constant k (1/time) where a zero-order rate k_0 (amount per time) is required and the reverse (A43); RT05 (semantic validator) refuses a half-life, a linear clearance or a dose-proportional exposure prediction for a process declared zero- or mixed-order, and refuses a first-order declaration used above its declared range (A31, A39); RT07 (reasoning engine) selects the integration form accordingly. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. The order determines whether the exposure prediction behind P017 ReassessmentRequired may be scaled linearly from a dose change, so a wrong order silently corrupts that predicate's input. [authoring judgment]

## 19. Executable check
`declare_order(process, order, range)` and `predict_exposure(dose, model)`. The validator refuses an order declared without a concentration range, refuses a constant half-life requested for a zero-order process, refuses linear dose scaling of exposure when the order is zero or mixed, and refuses a first-order declaration whose range overlaps a declared Michaelis constant.

## 20. Falsifier
If an agent declared first-order over a range showed a greater-than-proportional rise in steady-state concentration across infusion rates within that same range, in the same patients and with assay linearity confirmed, the declaration for that range would be wrong, and a two-value classification would be shown to be too coarse for that agent.

## 21. Competency questions
- Does exposure scale with dose for this agent over the range I am dosing in?
- Is a constant half-life a valid summary for this process, or does the elimination time depend on the amount present?
- Has inhibition or an impaired pathway pushed this agent out of its first-order range?

## 22. Axiom bindings
- A31 Boundary-condition obligation: an order is asserted only with the concentration range over which it holds.
- A34 Semantic determinacy: the value set (first, zero, mixed) is closed and declared, so a validator can decide it.
- A43 Unit compatibility: first-order and zero-order rate constants have different dimensions and cannot be interchanged.
- A39 Model-error allowance: an order fitted in a healthy range may not hold in saturation, inhibition or organ failure.

## 23. Source register
- S1: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S2: Pfizer, DILANTIN (phenytoin sodium) capsules, US prescribing information, dosage and administration and clinical pharmacology (revision to confirm).
- S3: Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; ethanol pharmacokinetics (chapter and page to confirm).
- S4: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.

## 24. Known gaps and limitations
Release finding: the definition offers two values, first-order and zero-order, but the commonest clinically important case (phenytoin, and the child class Capacity-limited kinetics BCSO:0590) is neither; it is mixed order. The value set should be three-valued, or the definition should say that zero-order covers the saturated limit of a mixed-order process. This record declares a three-valued set in field 5 and says so here rather than redefining the class. Release finding: the definition treats input and elimination alike, but a zero-order input is a design choice of the regimen while zero-order elimination is a finding about the system; the two deserve separate readings. The relation set has no "classifies" relation, so every tie to a classified process is made with BCSOR:103 is about. Wanted link: BCSOR:101 BCSO:0620 Kinetic rate constant, Tier 3. The ethanol elimination rate in field 16 is a textbook range, cited at book level with page to confirm.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
