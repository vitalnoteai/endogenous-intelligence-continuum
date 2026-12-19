---
id: BCSO:0612
label: Washout period
module: M21
parent: BCSO:0222
constraints: A02, A31, A45, A39
predicates: none
links:
  - BCSOR:101 BCSO:0578 | derived from: a washout period is computed from the elimination half-life of the agent and of any active product
  - BCSOR:044 BCSO:0597 | follows: the washout period follows the last administration and runs while elimination proceeds
  - BCSOR:069 BCSO:0221 | starts at: the washout period starts at the offset of administration, not at the last observed effect
  - BCSOR:115 BCSO:0575 | gates: a completed washout gates the next administration event when agents must not overlap
  - BCSOR:027 BCSO:0605 | moderated by: pathway induction moderates it, because induced capacity outlasts the inducer's own elimination
  - BCSOR:098 BCSO:0288 | has hazard: an inadequate washout carries the hazard of carryover, overlapping action and interaction between the old and new agent
---
# BCSO:0612 Washout period

## 1. Identity
ID BCSO:0612, label Washout period, module M21 Pharmacokinetics & Exposure, release parent BCSO:0222 Duration (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "Interval after discontinuation during which exposure declines to a declared negligible level."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A temporal specification: a declared interval, with a start, a length and a criterion for its end. Parent Duration (BCSO:0222) fits. The interval is prescribed, not observed; what is observed is the exposure that declines during it. [authoring judgment]

## 3. Scope and distinctions
An instance is one interval declared for one agent and one purpose: the interval between the last dose of one agent and the first dose of its replacement; the between-period interval in a crossover study; the interval before re-testing a patient off treatment.
- Duration BCSO:0222 (parent): the general class; this one adds the discontinuation start and the negligible-exposure criterion.
- Elimination half-life BCSO:0578: the quantity a washout is computed from; the washout is a multiple of it, declared rather than measured.
- Offset BCSO:0221: the temporal boundary a washout starts at.
- Elimination BCSO:0597: the process that occurs during it.
- De-escalation BCSO:0415 and discontinuation: changes in the regimen; the washout is the interval that follows one.
- Rebound effect BCSO:0337: a physiological consequence that can occur during a washout; the washout does not assert that the system has returned to baseline, only that exposure has fallen, which is the distinction field 9 turns on.
- A washout that is declared for an effect rather than an exposure (waiting for platelet function to recover after an irreversible inhibitor) is a different quantity, governed by turnover rather than by elimination, and should be declared as such.

## 4. Necessary conditions
- A declared start: the time of last administration (or of the end of an infusion), not the last observed effect.
- A declared negligible level: a fraction of steady-state exposure, a concentration threshold, or a stated number of half-lives, with the criterion written down.
- A basis in the elimination of everything that matters: the parent agent and any active product, plus any induced or inactivated pathway that has not yet recovered.

## 5. Required attributes
- `agent_ref`, `active_product_refs[]`, `start_time` (last dose or end of infusion), `length`, `negligible_criterion`, `governing_half_life` (which species it was computed from), `population_ref`, `purpose` (switch, crossover, re-test, re-challenge), `pathway_recovery_required`.

## 6. Connections
- is_a BCSO:0222 Duration (parent).
- derived from (BCSOR:101) BCSO:0578 Elimination half-life: the quantity it is a multiple of.
- follows (BCSOR:044) BCSO:0597 Elimination: the interval runs while elimination proceeds; BCSO:0597 records the same ordering from its own side.
- starts at (BCSOR:069) BCSO:0221 Offset: the temporal boundary of administration.
- gates (BCSOR:115) BCSO:0575 Administration event: the next administration waits on it.
- moderated by (BCSOR:027) BCSO:0605 Pathway induction: induced capacity decays on protein turnover, not on the agent's half-life.
- has hazard (BCSOR:098) BCSO:0288 Hazard: carryover and overlap.
- Wanted: BCSO:0616 Context-sensitive half-time (Tier 3), which is the correct governing quantity after a long infusion.

## 7. Domain profile bindings
Not warranted: a washout is a protocol-declared interval rather than a coded clinical finding, and study data standards carry it as a visit schedule element rather than as a terminology code.

## 8. Physiological exemplar
The washout of the infused pressor in the shared exemplar is short: noradrenaline's mean half-life is about 2.4 minutes, so exposure falls to a few percent of steady state within roughly fifteen minutes of stopping the infusion, which is why the agent can be weaned and restarted in minutes [S1, high] [authoring judgment]. Esmolol behaves the same way by design, with a half-life of about 9 minutes, which is why it is the beta-blocker chosen in unstable patients [S2, moderate]. The contrast is the patient on chronic oral metoprolol: with a half-life of several hours, stopping it does not restore the heart-rate response for the better part of a day, so a shock index measured that evening is still being read through residual beta-blockade [S3, moderate] [authoring judgment]. The general rule used in crossover and bioequivalence designs is an interval of at least five half-lives of the agent and its active products, which leaves about three percent of steady-state exposure [S4, moderate] [S5, high].

## 9. Failure and pathophysiology
Washouts fail when the governing quantity is the wrong one. An active product with a longer half-life than the parent governs, not the parent [S5, high]. After a long infusion of a lipophilic agent, redistribution from peripheral tissue makes the effective decline far slower than the terminal half-life implies, which is the context-sensitive half-time problem [S5, high]. Mechanism-based inactivation or induction of a pathway outlasts the agent that caused it, so an interaction can persist through a washout that was long enough for the drug itself [S5, moderate]. And a washout computed from healthy-population half-lives is too short in organ failure, which is precisely the population in which switching happens [S5, high]. The separate failure is to treat negligible exposure as a restored baseline: receptor up-regulation after chronic beta-blockade, and other adaptations, persist beyond the drug, so a rebound can occur inside or after a formally adequate washout [S3, moderate].

## 10. Observables and measurement
Verified rather than measured: by concentration below a declared limit (a pre-dose concentration in a crossover design), by absence of effect on a declared pharmacodynamic marker, or simply by elapsed time against the declared multiple of half-lives [S4, moderate] [S5, high]. Elapsed time is the weakest form, because it assumes the half-life used applies to this patient (A39).

## 11. Temporal behaviour
Exposure declines exponentially during the interval under first-order elimination, so the fraction remaining after n half-lives is 2^(-n): about 6 percent at four and about 3 percent at five. Under zero-order or saturable elimination there is no fixed multiple and the decline is slower at first and then abrupt, so a half-life-based washout is invalid; under capacity-limited kinetics the interval must be computed from the saturation parameters instead [S5, high].

## 12. Clinical reasoning use
Question: how long after stopping is this agent, and everything it left behind, no longer acting? Ignoring the question causes overlap toxicity when a new agent is started too early, and misread off-treatment assessments when a test is done too soon; the second error is quieter, because the result looks like data about the patient rather than about the drug. [authoring judgment] The practical rule is to compute from the longest-lived relevant species and to declare whether the criterion is exposure or restored function, since those give different answers [S5, high].

## 13. Intervention and pharmacological evidence
Crossover and bioequivalence designs require a washout sufficient for elimination, conventionally at least five half-lives between periods, as stated in regulatory bioequivalence guidance [Evidence: guideline] [S4, moderate]. Labels specify fixed washout intervals before switching between agents whose overlap is hazardous, and those intervals are often set by pharmacodynamic recovery rather than by elimination [Evidence: guideline] [S3, moderate]. The exponential decline the rule rests on is a first-order kinetics consequence [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
A cool-down after a rollback before baseline behaviour is assessed: caches must expire, in-flight requests must drain and autoscaled capacity must shrink before a measurement of the reverted system means anything. The same two traps appear: a derived artefact with a longer time-to-live than the thing rolled back governs the wait, and a scaled-up pool is still scaled up, so the system is not at baseline even when the change is gone. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Under first-order elimination, C(t) = C_0·e^(-k·t) with k = ln2/t_half, so the time to reach a fraction f of the starting exposure is t = t_half·log2(1/f), and n = log2(1/f) half-lives: n = 4 for f about 0.06, n = 5 for f about 0.03, n = 7 for f below 0.01. The governing half-life is the maximum over the parent and its active products, t_half,gov = max(t_half,P, t_half,M1, ...). Where a pathway was inactivated or induced, the washout must also cover enzyme recovery, with time constant 1/k_deg, so t_washout = max(n·t_half,gov, m/k_deg).

## 16. Parameters and ranges
- conventional washout expressed in half-lives | n_washout | at least 5 | half-lives | [S4, moderate]
- fraction of steady-state exposure remaining after 5 half-lives | f_remaining_5 | about 0.03 | dimensionless | [S5, high]
- noradrenaline mean half-life, which governs its washout | t_half_NE | about 2.4 | min | [S1, high]
- esmolol elimination half-life | t_half_esmolol | about 9 | min | [S2, moderate]
- metoprolol elimination half-life | t_half_metoprolol | about 3 to 7 | h | [S3, moderate]

## 17. Computational realization
A `WashoutPeriod{agent_ref, start_time, length, criterion, governing_species}` attached to a regimen change or a study design, evaluated as a gate. RT05 (semantic validator) refuses a washout computed from the parent's half-life when a declared active product has a longer one, refuses a half-life-based washout for an agent declared zero- or mixed-order, and refuses one that ignores an unrecovered induced or inactivated pathway (A02, A31); RT09 (action gate) blocks the next administration event until the declared interval has elapsed or the declared concentration criterion is met; RT06 (monitoring scheduler) places the off-treatment assessment after, not during, the interval. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. A declared washout is what makes an off-treatment observation admissible evidence, so it conditions the inputs to P017 ReassessmentRequired: an assessment taken inside a washout is not evidence about the untreated state. [authoring judgment]

## 19. Executable check
`washout(agent, criterion, patient)` returns the required interval and a pass or fail for a proposed next action. It refuses a washout with no declared negligible criterion, refuses one shorter than the governing species requires, refuses a half-life-based computation for a saturable agent, refuses to start the clock at the last observed effect rather than at the last dose, and refuses to certify an off-treatment assessment scheduled before the interval has elapsed.

## 20. Falsifier
If, after a declared five-half-life washout of an agent with first-order kinetics and no active products, measured pre-dose concentrations in the same patients were still a substantial fraction of steady state, the half-life basis of the interval would be wrong for that agent, most likely because the terminal half-life used does not govern its decline.

## 21. Competency questions
- How long after the last dose is this agent's exposure negligible, and by what criterion?
- Which species governs that interval, the parent or a product, and was an infusion long enough to make redistribution govern instead?
- Is an off-treatment measurement or a switch to the next agent admissible yet?

## 22. Axiom bindings
- A02 State-time binding: the interval is indexed to the last administration, and any state assessed within it is a treated state, not an untreated one.
- A31 Boundary-condition obligation: the negligible level is declared, so the interval's validity limit is explicit rather than implied.
- A45 Reference contextuality: the half-life used names the population and regime it came from, since washout in organ failure differs from the label population.
- A39 Model-error allowance: a half-life-based washout is out of distribution for saturable kinetics, long infusions of lipophilic agents, and unrecovered pathway inactivation.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S3: Novartis, LOPRESSOR (metoprolol tartrate) tablets and injection, US prescribing information, clinical pharmacology and warnings on abrupt cessation (revision to confirm).
- S4: US Food and Drug Administration, Bioequivalence studies with pharmacokinetic endpoints for drugs submitted under an ANDA, guidance for industry (washout between periods in crossover designs; revision and section to confirm).
- S5: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: the definition fixes the criterion on exposure ("exposure declines to a declared negligible level"), but a large share of real washouts are declared on restored function (platelet turnover after an irreversible inhibitor, receptor re-regulation after chronic beta-blockade, enzyme resynthesis after mechanism-based inactivation), where exposure is long gone and the system is still not at baseline. Either the definition should admit a function criterion or the release needs a separate recovery-interval class; this record requires the criterion type to be declared in field 5 and refuses the mismatch in field 19. Release finding: the definition says "after discontinuation" without saying that the clock starts at the last dose rather than at the last observed effect, which is a common practical error; the record states it in field 4. Release finding: BCSOR:115 gates has a permission gate or precondition as its domain, and a duration is neither, so the gating link to Administration event BCSO:0575 is a stretch; the clean form would be a validation obligation that references the washout. Wanted link: BCSOR:101 BCSO:0616 Context-sensitive half-time, Tier 3, which is the quantity that should govern after a long infusion and which this record can currently only name in prose. The five-half-life convention is cited to regulatory guidance whose exact section is to confirm, so it is graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
