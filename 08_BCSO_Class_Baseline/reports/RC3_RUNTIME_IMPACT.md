# What the RC-3.0 classes do for the runtime

Written 2026-12-18 against `release_rc3/` and `graph/bcso_graph.json` (880 nodes, 5,275 edges).
Non-normative. Everything here is checkable: the counts come from the records and the graph, and the
behavioural claims come from `tests/case_pressor_betablocker_shock.py`, whose report is beside this file.

## The short answer

RC-2.2 gave the runtime a complete vocabulary for *watching a system fail and judging whether it has
recovered*. It had almost no vocabulary for *acting on what it diagnosed*. Private testing showed that
shape directly: the loop found hidden causal links reliably, and its treatment step could not act on the
finding. RC-3.0 adds 580 classes, of which the load-bearing part is a chain the runtime did not have:

    diagnosed mechanism -> mechanism of action -> target -> binding -> efficacy -> response
                                 ^                                                    |
                                 |              dose -> exposure -> clearance ---------+
                                 +-- counteracts (BCSOR:126) --------------------------+

Before RC-3.0 a BCSO intervention was an opaque token: a thing you do, with a rationale in free text, an
intensity and an outcome. After RC-3.0 an intervention has parts the runtime can reason over, each with
its own parameters and failure modes. That is the whole point of the release. It is vocabulary, not code;
the last section says plainly what still needs code.

## 1. Which runtime components can take the new classes as inputs

Each new record names the runtime components that would read it (field 17, computational realization).
Counting the 580 new records:

| Component | Name used across the records | New classes naming it | What it gains |
|---|---|---|---|
| RT05 | semantic validator | 515 | The bulk of the release. Refusals that were impossible before: converting bits to J/K without a microstate distribution (0863); reading a weight-based dose as a label dose (0513, 0509); treating occupancy as response without a reserve term (0557, 0571); equating IC50 and Ki without the probe concentration (0562); reading an exposure target where the agent is titrated to a response target (0581, 0409). |
| RT11 | monitor | 307 | Time structure for interventions: expected-response windows (0406 monitoring plan, 0166), half-life-sized settling delays before a rate change is judged (0578, 0612), desensitization and tachyphylaxis watches (0328, 0341), rebound watches on withdrawal (0337), reassessment obligations on implementation failure (0437). |
| RT07 | reasoning engine | 258 | A mechanism layer under a hypothesis: mechanism of action (0524), mode of action (0544), target engagement (0438), on- and off-target effect (0549, 0527), interaction perpetrator and victim (0416, 0417), endotype (0397). Also the diagnostic-performance layer: sensitivity, specificity, predictive value with prevalence, calibration (0374, 0375, 0377, 0378). |
| RT09 | assurance kernel | 168 | Obligation as a first-class class (0446, now the parent of Validation obligation 0211 and the second source of P008), consent and decisional capacity (0444, 0445), accountability and principal (0443, 0447), duty of care (0454), loop autonomy level (0453), change control plan (0449). |
| RT04 | type and unit checker | 160 | Units and scales that did not exist: exposure metrics and their units (0580), kinetic parameters (0603), the entropy unit split (0863), conductance forms with different units (0860), ICF qualifier scales (0782, 0786), inverse-ordered quantities such as EC50 and K_D where "higher is better" is wrong (0530, 0539). |
| RT06 | event-sourced state store | 145 | Administration events (0575) with route (0587) and formulation (0593); dose adjustments (0401) as revisions of a regimen; knowledge-base versions (0826) and model updates (0831) as events. |
| RT08 | planner | 142 | Dosing regimen (0402) with titration rule (0409), loading and maintenance dose (0420, 0421) as parts; de-escalation (0415) and weaning (0442) as planned reductions; combination reference models (0414, 0429, 0434) so a two-agent plan has a null to be judged against. |
| RT03 | ontology and profile resolver | 97 | Where the domain profiles must now carry values: pharmacological constants per agent-target pair, ICF code sets, case definitions (0384), reference standards (0477). |
| RT12 | provenance and replay | 79 | Preregistration (0848), study protocol (0840), endpoint hierarchy (0845), epistemic status (0818) — the objects a replay needs so a decision can be re-judged against the knowledge state it was made in. |
| RT10, RT13, RT14, RT01, RT02 | executor, audit, export, state store, working set | 8, 2, 1, 2, 3 | Barely touched. RT10 in particular is named by four different roles across the existing records, and no canonical RT01–RT14 list exists in this repository. That is a gap to close before anyone writes code against these names. |

## 2. Which predicates can now be evaluated from more of the record set

RC-3.0 changes the predicate table in four places and gives all eighteen predicates more classes to read.
`source_basis` changes (`release_rc3/UBSRL_predicates_rc3.csv`, from the RC-2.3 proposal):

- **P002 Compensated** drops BCSO:0092 Common-cause failure, a transcription error in RC-2.2 that forced
  an unnatural binding. The useful content of that binding (channels sharing one upstream dependency are
  not independent evidence of compensation) now lives in 0092's field 12.
- **P003 StrainedCompensation** adds BCSO:0042 Control effort, the class that supplies its
  `ControlEffortAboveBaseline` term, and states that effort is read on profile-named channels and that a
  falling effort proxy during decompensation is not strain resolving. This closes the single most
  dangerous reading in the haemorrhage case test (a falling heart rate read as relief).
- **P008 ObligationsResolved** adds BCSO:0446 Obligation, so the predicate has a class for the thing it
  resolves rather than only for one kind of it.
- **P017 ReassessmentRequired** adds BCSO:0437 Implementation failure, so "the drug never reached the
  patient" is a distinct trigger from "the drug did not work".
- **P018 MechanismMatched** names the decision threshold BCSO:0130 explicitly instead of an undefined
  "action threshold".

Beyond the table, the new records give each predicate more classes that claim a role in it
(front matter binding or field 18): P017 is read by 152 new classes, P018 by 114, P007 ActionAdmissible
by 138, P006 EvidenceSufficient by 92. The two interesting cases:

- **P018 MechanismMatched was unevaluable from the graph before this release.** Nothing joined a drug's
  mechanism to the diagnosed mechanism, so the runtime could state what an agent does and what was wrong
  with the patient and had no way to say that the one answers the other. The Tier 1 gate test found this,
  and it is the reason BCSOR:126 counteracts / counteracted by was added. 38 links now use it, starting
  with 0524 Mechanism of action -> 0114 Mechanism hypothesis.
- **P017 ReassessmentRequired now distinguishes three failure routes** that RC-2.2 collapsed:
  nonresponse (0150), implementation failure (0437, the drug not delivered), and treatment-refractory
  state (0441, delivered and adequate and still not working). These have different next actions, and a
  runtime that cannot tell them apart will escalate the dose when it should check the line.

## 3. What reasoning becomes possible that was not possible before

Each of these is demonstrated or blocked in `tests/case_pressor_betablocker_shock.py` (12 of 12
structural steps joined, 9 of 9 expectations pass), not asserted:

1. **Dose to exposure to effect, as a computation.** The case reads clearance, volume of distribution
   and half-life from the records (0577, 0583, 0578), derives k = CL/Vd, and computes how long a rate
   change takes to reach steady state. Before RC-3.0 there was no class whose field 16 could hold those
   constants.
2. **Titration as a control loop with a lag.** The titration rule 0409 reads the regulated variable
   against its target, and the case shows that checking pressure every 2 to 3 minutes while a rate change
   needs about 10 minutes to settle makes the loop overshoot. That is a real, checkable finding about a
   real protocol, and the vocabulary is what made it expressible.
3. **Why a treatment stops working, as three different things.** Desensitization (0328, receptor-level,
   minutes to hours), tachyphylaxis (0341, faster, not overcome by escalation), and treatment-refractory
   state (0441, the individual patient's state). RC-2.2 had none of these; the case shows the required
   rate rising from 14 to 28 micrograms a minute under desensitization and crossing the handover threshold.
4. **A drug that hides a sign.** Beta-blockade is now an antagonist at a receptor (0518 -> 0635) that
   inhibits compensation (0518 -> 0065). The runtime can hold "this patient's heart rate is low because
   the drug blocks the receptor" separately from "this patient is not in shock". Records in M05, M20, M22
   and M03 all refuse the second reading in their executable checks.
5. **Treatment answering diagnosis.** BCSOR:126 lets the graph carry the claim that alpha-1 agonism
   opposes vasoplegia. P018 still needs the profile's evidence threshold to return TRUE, but the claim is
   now in the graph rather than in prose.
6. **Diagnostic performance with prevalence.** Sensitivity and specificity (0374, 0375) plus prevalence
   (0778) give predictive value (0377); calibration (0378) and dataset shift (0811) say when a deployed
   model's numbers stop meaning what they meant at development. The worked case is the external
   validation of a widely deployed sepsis model at AUROC 0.63 against a developer-reported 0.76 to 0.83.
7. **Prevention upstream of the loop.** Primary, secondary, tertiary, quaternary and primordial
   prevention (0793, 0798, 0803, 0795, 0809), susceptibility and population immunity (0779, 0791), and
   screening with its detectable preclinical phase (0797, 0806). This is the layer that lets a closed
   lifecycle loop act before onset rather than only after.
8. **Gain, learning rate and precision as modulated quantities.** M22 and M23 give the vocabulary in
   which a hormone or neuromodulator changes a controller's gain, threshold or learning rate (0631,
   0632, 0644 inverted-U), with the honest computational counterparts (gain scheduling, learning-rate
   schedules) and the places the analogy breaks. This is the mechanism Cody named: modulation as the way
   a fixed architecture is made to behave differently without rewriting it.

## 4. What is still only vocabulary

Stated plainly, because the distinction matters more than the headline count.

- **No runtime code reads any of this.** RT01 to RT14 are names in records, not modules in this
  repository. The deposit holds a manuscript, data and recalculation scripts; the Physenic runtime is not
  in it. Every claim above is "the vocabulary now supports X", not "the runtime now does X".
- **The names themselves are not pinned.** There is no canonical RT01–RT14 list anywhere in the
  repository, and RT10 is called four different things across the records. Before code is written against
  these names, the list has to be fixed in the frozen core or in a release layer.
- **The pharmacodynamic constants are not in the records, and mostly should not be.** EC50, E_max, E0,
  intrinsic efficacy and the dose-ratio shift exist as formulas (form rows), because their values are
  agent-, tissue- and assay-specific and belong in domain profiles. The case test therefore still falls
  back on four values marked SYNTHETIC. The classes say what must be supplied and in what units; no
  domain profile supplies it yet. That is the next concrete piece of work, and it is data entry against a
  source, not ontology.
- **1,298 numeric parameter rows across 506 new classes are mostly from knowledge, not from opened
  sources.** Agents were told to cite only sources they are confident exist and to mark unverified pages
  "to confirm", and they did, but a verification pass like the one done for the original 300 has not been
  run on these. Treat every number here as needing that pass before publication. One citation was
  corrected during this work: the 0.01 to 1 microgram per kilogram per minute noradrenaline range is
  common practice, not a US label dose (the label doses 8 to 12 then 2 to 4 micrograms a minute), and is
  now marked as authoring judgment everywhere it appears.
- **71 wanted links are recorded and unmade**, most because no relation in the set expresses the tie. The
  requests that recurred across many modules, and that a later release should consider:
  *produces / produced by* (process to its information or material output, with no causal burden),
  *counteracts* in more directions than BCSOR:126 allows, a *contrasts with / trades off against*
  relation for sibling classes separated by one differentia, *expressed by* (receptor to its bearer),
  *quantified by* (process to the parameter that summarises it), a signed pair *increases / decreases
  activity of*, and a way to mark a quantity's direction of merit so a naive ranking does not invert
  EC50 and K_D.
- **Known internal tensions the records themselves flag.** All 580 new records carry a field-24 findings entry, and a large
  share of them record a place where the definition, parent or tier made the record awkward. The ones
  that affect reasoning rather than tidiness: BCSO:0504 Fixed point is parented to Attractor but its definition covers unstable
  invariant states, so it is not a subclass of its parent; BCSO:0878 Resonance is parented to Emergent
  property although a linear resonance is fully reducible; BCSO:0472 Temporal fluctuation is parented to
  Rate of change although it is defined by the absence of a trend; BCSO:0092's P002 listing (now fixed in
  this layer) was a transcription error in a frozen file. RC-2.2 itself is untouched and
  `tests/test_frozen_core.py` fails if a byte of it changes.
- **The label and the level.** Every one of the 580 new records is CM0, the lowest claim-maturity level. None
  carries a validated claim. The release is a vocabulary proposal with executable checks, and it is
  honest about that in field 25 of all 580 records.

## 5. How to check any of this

```
cd 08_BCSO_Class_Baseline
python3 tools/check_module.py --all-written            # 28 modules, 880 records
python3 tests/test_frozen_core.py                      # RC-2.2 unchanged
python3 tests/case_baroreflex_hemorrhage.py            # the original 300 still reason
python3 tests/case_pressor_betablocker_shock.py        # the new chain reasons
BCSO_RELEASE=2.2 python3 tools/check_module.py --all-written   # frozen core alone
```

`BCSO_MAX_TIER` narrows the scope to a tier; `release_rc3/scope.json` holds the default.
