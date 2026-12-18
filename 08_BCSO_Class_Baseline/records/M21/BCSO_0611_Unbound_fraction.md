---
id: BCSO:0611
label: Unbound fraction
module: M21
parent: BCSO:0603
constraints: A43, A45, A39, A12
predicates: none
links:
  - BCSOR:077 BCSO:0240 | the unbound fraction has the quantity kind dimensionless ratio, bounded between 0 and 1
  - BCSOR:025 BCSO:0577 | contributes to: for a low-extraction agent the unbound fraction scales clearance, since only unbound agent is available to eliminating pathways
  - BCSOR:025 BCSO:0609 | contributes to: only the unbound agent crosses into the biophase, so the unbound fraction sets target-site exposure
  - BCSOR:027 BCSO:0016 | moderated by: system state moderates it, since hypoalbuminaemia, uraemia and the acute-phase response change binding
  - BCSOR:032 BCSO:0104 | the unbound fraction carries uncertainty, because free-concentration measurement is method-sensitive and temperature-sensitive
---
# BCSO:0611 Unbound fraction

## 1. Identity
ID BCSO:0611, label Unbound fraction, module M21 Pharmacokinetics & Exposure, release parent BCSO:0603 Kinetic parameter (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "The fraction of an agent or messenger in a compartment not reversibly bound to carriers, and therefore available to cross boundaries, engage targets or be eliminated."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quantity: a dimensionless ratio of unbound to total concentration in a declared compartment, used as a model parameter. Parent Kinetic parameter (BCSO:0603) fits for the pharmacokinetic reading; for an endogenous messenger (the free fraction of a hormone) the same quantity is a property of the signalling system rather than of a disposition model, which the merged definition acknowledges by naming messengers. [authoring judgment]

## 3. Scope and distinctions
An instance is the unbound fraction of one agent or messenger in one compartment under declared conditions: the unbound fraction of noradrenaline in plasma; of phenytoin in plasma in hypoalbuminaemia; of a hormone in plasma against its carrier protein.
- Clearance BCSO:0577 and Volume of distribution BCSO:0583: parameters this one enters, through the free-drug principle.
- Target-site exposure BCSO:0609: the consequence; the unbound plasma concentration is still a plasma quantity, not a site one.
- Carrier-bound reservoir BCSO:0660 (Tier 3, M22): the bound pool itself, treated as a buffer.
- Occupancy BCSO:0548 (M20): the fraction of target bound by ligand, not the fraction of ligand unbound by carriers. The two are routinely confused because both are called binding; the test is what the denominator counts, targets or agent molecules.
- Binding BCSO:0519: the process; this class is a steady-state ratio produced by it.
- The fraction is compartment specific: a plasma unbound fraction and a tissue unbound fraction are different instances, and only a declared pair gives a partition coefficient.

## 4. Necessary conditions
- A declared compartment and a declared binding species (albumin, alpha-1-acid glycoprotein, a specific carrier).
- Reversible binding, at equilibrium over the measurement interval; irreversible or covalent binding removes agent rather than buffering it.
- A declared method and conditions (temperature, pH, dilution), because measured free fraction depends on them.

## 5. Required attributes
- `agent_ref`, `compartment_ref`, `binding_species[]`, `value` (0 to 1), `method`, `temperature`, `total_concentration` at which it was measured, `population_ref`, `albumin` or carrier concentration, `time`.

## 6. Connections
- is_a BCSO:0603 Kinetic parameter (parent).
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: a dimensionless ratio bounded by 0 and 1.
- contributes to (BCSOR:025) BCSO:0577 Clearance: for low-extraction agents, clearance is proportional to it.
- contributes to (BCSOR:025) BCSO:0609 Target-site exposure: only unbound agent crosses.
- moderated by (BCSOR:027) BCSO:0016 System state: hypoalbuminaemia, uraemia and acute-phase changes in alpha-1-acid glycoprotein.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: method dependence of free-concentration measurement.
- Incoming: BCSO:0598 Excretion and BCSO:0594 Distribution are moderated by it; BCSO:0643 Hormone has it as a quality.
- Wanted: BCSO:0660 Carrier-bound reservoir (Tier 3), the bound pool this fraction is the complement of.

## 7. Domain profile bindings
Laboratory profiles code free and total concentrations of specific agents as distinct analytes (free versus total phenytoin is the standard example), so the free fraction is represented as the pair of coded results rather than as a single coded quantity [S3, moderate].

## 8. Physiological exemplar
Noradrenaline is about 25 percent bound to plasma proteins, so its unbound fraction is about 0.75; most of the circulating amine is free to engage adrenoceptors and to be taken up and metabolised, which is consistent with its very high clearance [S1, high]. The instructive contrast is a highly bound agent in critical illness: phenytoin is extensively albumin bound, and in hypoalbuminaemia its unbound fraction roughly doubles, so a total concentration in the usual target range can correspond to a free concentration in the toxic range, and the patient is toxic at a "normal" level [S2, moderate] [S3, moderate]. Hypoalbuminaemia is common in critical illness, which makes this the routine case rather than the exception in that population [S4, moderate].

## 9. Failure and pathophysiology
Binding changes in three directions. Carrier concentration falls: hypoalbuminaemia in critical illness, nephrotic syndrome and liver disease raises the unbound fraction of acidic, albumin-bound agents [S4, moderate]. Carrier concentration rises: alpha-1-acid glycoprotein increases as an acute-phase protein, lowering the unbound fraction of basic agents [S5, high]. Binding sites are occupied or altered: uraemic retention solutes and displacing agents raise the unbound fraction [S2, moderate]. The reasoning failure is to read total concentrations as if binding were constant. The complementary error, however, is to over-correct: for a low-extraction agent given at a constant rate, a rise in unbound fraction raises clearance proportionally, so at steady state the unbound concentration returns towards its previous value while the total falls, which is why displacement interactions are usually far less important than they look, and why the free concentration, not the fraction, is what should be interpreted [S6, moderate] [S5, high].

## 10. Observables and measurement
Measured as the ratio of unbound to total concentration, with the unbound concentration obtained by equilibrium dialysis or ultrafiltration at 37 degrees Celsius, or estimated from albumin by a validated equation for specific agents [S3, moderate] [S5, high]. The method matters: dilution, temperature and pH shift the measured value, so a free fraction without its method is not interpretable (A45) [S5, high].

## 11. Temporal behaviour
Binding equilibrium itself is fast, on the scale of seconds, so the fraction can be treated as instantaneous within any clinical time step. What varies is the carrier: albumin falls over hours to days in critical illness and recovers over days to weeks, and alpha-1-acid glycoprotein rises over days in the acute-phase response, so the fraction must be time indexed with the carrier, not with the dose [S4, moderate] [S5, high].

## 12. Clinical reasoning use
Question: of the drug I can measure, how much is actually able to act? The error from ignoring it is the toxic patient with an in-range total level, and its mirror image, the dose increase given to a hypoalbuminaemic patient whose free concentration was already adequate. [authoring judgment] The practical rule follows from field 9: where binding is altered and the agent is highly bound with a narrow index, interpret the free concentration or an albumin-adjusted total, and do not simply scale the dose by the fraction [S3, moderate] [S6, moderate].

## 13. Intervention and pharmacological evidence
Free-concentration or albumin-adjusted interpretation of therapeutic drug monitoring for highly bound agents in hypoalbuminaemia is recommended practice in therapeutic drug monitoring guidance and critical-care pharmacokinetics [Evidence: expert consensus] [S3, moderate] [S4, moderate]. The analysis showing that changes in plasma protein binding alone rarely require dose changes for low-extraction agents is a reasoned pharmacokinetic argument supported by published cases [Evidence: mechanistic] [S6, moderate]. The free-drug principle itself, that only unbound agent engages targets and crosses membranes, is textbook pharmacology [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
The share of an input actively attended to versus held in inert storage: tokens inside the model's current attention window against those parked in a retrievable store, or messages in flight against those held in a buffer. Only the free share can act now, the two pools exchange rapidly, and shrinking the buffer raises the acting share without the total changing at all, which is exactly the displacement case. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
fu = C_u/C_total, bounded in [0, 1]. Against a single binding species, fu = 1/(1 + n·[P]/(K_d + C_u)), so it rises as the carrier concentration [P] falls and as total concentration saturates the sites. Consequences used elsewhere in the module: filtration clearance CL_filt = fu·GFR; hepatic clearance in the well-stirred model CL_H = Q·fu·CL_int/(Q + fu·CL_int), which reduces to fu·CL_int for a low-extraction agent and to Q for a high-extraction one, so fu scales clearance only in the restrictive case; and unbound steady-state concentration under a constant rate R, C_u,ss = R·fu/CL = R/CL_u, which is independent of fu for a low-extraction agent because CL itself is proportional to fu. Albumin-adjusted total concentration uses an agent-specific equation of the form C_adj = C_measured/(a·albumin + b).

## 16. Parameters and ranges
- noradrenaline unbound fraction in plasma, from about 25 percent bound | fu | about 0.75 | dimensionless | [S1, high]
- phenytoin unbound fraction in plasma with normal albumin | fu_phenytoin | about 0.1 | dimensionless | [S3, moderate]
- phenytoin unbound fraction in hypoalbuminaemia, roughly doubled | fu_phenytoin_lowalb | about 0.2 | dimensionless | [S3, moderate]
- adult serum albumin reference interval | albumin | about 35 to 50 | g/L | [S4, moderate]
- unbound clearance of a low-extraction agent | CL_u | CL/fu | L/min | [S5, high]

## 17. Computational realization
A `KineticParameter(kind=unbound_fraction)` with compartment, binding species, method and the carrier concentration it was measured at, stored as a dimensionless fraction. RT04 (type and unit checker) refuses a percent value assigned to a fraction field and refuses arithmetic mixing a bound percent with an unbound fraction (A43); RT05 (semantic validator) refuses a free-concentration interpretation without the method and temperature, refuses a value outside [0, 1], and refuses to scale a dose by a changed fu for an agent declared low-extraction at steady state, where the unbound concentration is fu-independent (A39); RT07 (reasoning engine) computes free concentrations, filtration clearance and albumin-adjusted totals. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. The unbound concentration is the exposure quantity P017 ReassessmentRequired should test against a target when the agent is highly bound and the patient's binding is abnormal; using the total instead is the commonest way that predicate's input is silently wrong. [authoring judgment]

## 19. Executable check
`unbound_fraction(agent, compartment)` and `free_concentration(total, fu)`. The validator refuses a value outside 0 to 1, refuses a percent passed as a fraction, refuses a free fraction without a declared method, temperature and carrier concentration, refuses to compare a free concentration with a total-concentration target range, and refuses a dose change justified only by a changed fu for a low-extraction agent at steady state.

## 20. Falsifier
If, for a highly albumin-bound agent, the measured unbound fraction were unchanged across a wide range of serum albumin in the same patients, with method held constant, the dependence of this parameter on carrier concentration would be wrong, and the hypoalbuminaemia exemplar in field 8 would fail.

## 21. Competency questions
- How much of the measured total concentration of this agent is free to act in this patient now?
- Has this patient's binding changed enough that total concentrations are misleading?
- Does a change in unbound fraction change the free exposure at steady state, or only the total?

## 22. Axiom bindings
- A43 Unit compatibility: a bound percent and an unbound fraction are different quantities; neither may be used where the other is expected without conversion.
- A45 Reference contextuality: a free fraction names the method, temperature, carrier concentration and population it was obtained under.
- A39 Model-error allowance: binding parameters from healthy plasma are out of distribution in critical illness, uraemia and the acute-phase response.
- A12 Uncertainty explicitness: an unmeasured free fraction is recorded as unknown, not defaulted to the healthy population value.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3 (plasma protein binding about 25 percent).
- S2: Benet LZ and Hoener BA, 2002, Changes in plasma protein binding have little clinical relevance, Clinical Pharmacology and Therapeutics 71(3):115 to 121.
- S3: Patsalos PN et al., 2008, Antiepileptic drugs: best practice guidelines for therapeutic drug monitoring, Epilepsia 49(7):1239 to 1276 (free phenytoin and albumin adjustment; page range to confirm).
- S4: Ulldemolins M, Roberts JA, Rello J, Paterson DL and Lipman J, 2011, The effects of hypoalbuminaemia on optimizing antibacterial dosing in critically ill patients, Clinical Pharmacokinetics 50(2):99 to 110.
- S5: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S6: Roberts JA, Pea F and Lipman J, 2013, The clinical relevance of plasma protein binding changes, Clinical Pharmacokinetics 52(1):1 to 8.

## 24. Known gaps and limitations
Release finding, symbol conflict: Tier 1 record BCSO:0574 Administered agent carries the row "noradrenaline plasma protein binding | fu_bound_NE | about 25 | percent", which is the bound percentage, not an unbound fraction; the symbol fu is conventionally the unbound fraction, so fu_bound_NE is misnamed and its value is the complement of what the symbol implies. This record uses fu for the unbound fraction, dimensionless, with the value about 0.75 derived from the same label statement. A case test that reads both records must not treat the two symbols as the same quantity, and the lead should rename the Tier 1 row (for example to pb_percent_NE) when Tier 1 is next revised; this record may not edit it. Release finding: the definition merges the pharmacokinetic unbound fraction with the endogenous messenger free fraction, which share the mathematics but not the measurement context or the parent (a messenger's free fraction is not a kinetic parameter of an administered agent); the merge from the EN source area is noted in the release row, and a profile should say which reading applies. Release finding: there is no relation from this parameter to the carrier or binding species that produces it, so albumin and alpha-1-acid glycoprotein appear only as field 5 attributes; a "bound by" reading of BCSOR:120 would fit if its domain allowed a carrier protein as the target. Wanted link: BCSOR:113 BCSO:0660 Carrier-bound reservoir, Tier 3. The phenytoin free-fraction values are the commonly cited approximations and vary with albumin, uraemia and assay, so they are graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
