> Applied. RC-2.2 was released from frozen status on 2026-12-18 and these changes were carried into the
> canonical RC-3.0 release: 88 applied, 34 already satisfied by classes or relations the release adds, and
> 12 deferred with the reason on the record. See release/RC-3.0/CHANGES_FROM_RC2.2.csv for what each one did,
> release/RC-3.0/source/rc23_applied.csv for how it was applied, and release/RC-3.0/change_accounting.json
> for the item-by-item accounting. This file is kept as the original analysis.

# BCSO-UBSRL RC-2.3 change proposal (draft)

Status: proposal only. RC-2.2 (`frozen_core/`) is frozen and is not edited. Machine-readable companion: `reports/rc23_changes.csv` (one row per change, same IDs).

## Basis
- Field 24 of all 300 records, collected with `tools/collect_field24.py` (review list: `reports/field24_review.md`, `reports/field24_review.csv`).
- `reports/BASELINE_FINDINGS.md` frozen-core findings.
- Link notes: the extractor scans link notes for stretched relations; the relation stretches are logged in field 24 rather than in link notes, so field 24 is the evidence used.
- Current text in each item is quoted from `frozen_core/*.csv` by the generator, not retyped.
- Each change cites the records that motivate it. Issues reported by several modules are merged into one change. Nothing is proposed without a record behind it.

Priority: **P1** blocks correct predicate evaluation or causes wrong inference; **P2** typing or consistency; **P3** editorial. Source-basis additions are P2 unless the listed ID is wrong or the predicate's term has no class at all (P1).

## Summary

| Type | P1 | P2 | P3 | Total |
|---|---|---|---|---|
| predicate_source_basis | 2 | 13 | 0 | 15 |
| parent | 0 | 16 | 1 | 17 |
| definition_text | 5 | 9 | 4 | 18 |
| new_class | 2 | 6 | 1 | 9 |
| new_relation | 1 | 15 | 3 | 19 |
| relation_domain_range | 0 | 7 | 10 | 17 |
| typo | 0 | 0 | 5 | 5 |
| overlap_resolution | 0 | 10 | 14 | 24 |
| **All** | 10 | 76 | 38 | 124 |

Compatibility: 88 additive or clarifying, 36 breaking (see the last section).

### P1 changes
- **C001** (predicate_source_basis): P002 source_basis lists BCSO:0092 Common-cause failure; remove it and confirm the intended compensation class.
- **C002** (definition_text): P002: define DeficitPersists (dysfunction or resource deficit) and whether external support counts as CompensationActive.
- **C003** (definition_text): P003: strain must not 'resolve' by failing; effort on named channels, not a single heart-rate proxy (case test t=35).
- **C008** (predicate_source_basis): P008 covers all critical obligations but its basis is only Validation obligation; add the general Obligation class.
- **C010** (definition_text): P009 and BCSO:0235 Recovered state list different conditions; align the class definition with the predicate.
- **C017** (definition_text): P018 'action threshold' is not a class; name Decision threshold BCSO:0130.
- **C037** (definition_text): Risk BCSO:0129 holds probability and probability-times-consequence in one class; require the declared form.
- **C051** (new_class): New class Obligation (parent Requirement); Validation obligation moves under it.
- **C052** (new_class): New class Implementation failure, a P017 trigger with no class.
- **C090** (new_relation): New relation indicator of / proxy for, needed to evaluate P018's proxy clause.

## Predicate source_basis

### C001 · P1 · P002; BCSO:0092
- Current: UBSRL_predicates_v2.2.csv P002 source_basis: "BCSO:0065; BCSO:0092"
- Proposed: Remove BCSO:0092. Replace it with the intended compensation class once the RC-2.2 author confirms it. Records guess BCSO:0066 Compensatory mechanism or BCSO:0067 Compensatory capacity; neither is confirmed.
- Rationale: BCSO:0092 is Common-cause failure, which has nothing to do with compensation. Two modules found it independently; it reads as a transcription error. The checker forces 0092 to bind P002, so a failure-mode record is an input to a compensation predicate. Records: BCSO:0065; BCSO:0092.
- Impact: P002 binding set; 0092 drops its P002 role in field 18; whichever ID is added must bind P002.
- Compatibility: breaking (removes a required binding)

### C004 · P2 · P003
- Current: UBSRL_predicates_v2.2.csv P003 source_basis: "BCSO:0050; BCSO:0069; BCSO:0072; BCSO:0073"
- Proposed: Add BCSO:0042 Control effort and BCSO:0223 Trend.
- Rationale: P003's terms ControlEffortAboveBaseline and AdverseSustainabilityTrend rest on these classes, but neither is listed, so the checker does not require them to bind P003. Records: BCSO:0042; BCSO:0223.
- Impact: 0042 and 0223 must bind P003.
- Compatibility: additive (new required bindings)

### C005 · P2 · P005
- Current: UBSRL_predicates_v2.2.csv P005 source_basis: "BCSO:0050; BCSO:0051; BCSO:0068; BCSO:0283"
- Proposed: Add BCSO:0231 Decision horizon.
- Rationale: P005 takes a horizon H and A06 requires one, but no predicate names the horizon class. Records: BCSO:0231.
- Impact: 0231 must bind P005.
- Compatibility: additive (new required binding)

### C006 · P2 · P006
- Current: UBSRL_predicates_v2.2.csv P006 source_basis: "BCSO:0101"
- Proposed: Add BCSO:0103 Evidence sufficiency, BCSO:0109 Provenance record and BCSO:0110 Freshness.
- Rationale: P006 tests freshness, provenance and sufficiency but names only the evidence set. (0245, 0248 and 0250 also bind P006 by role; not proposed as required.) Records: BCSO:0101; BCSO:0103; BCSO:0109; BCSO:0110.
- Impact: Three records gain a required P006 binding.
- Compatibility: additive (new required bindings)

### C007 · P2 · P007
- Current: UBSRL_predicates_v2.2.csv P007 source_basis: "BCSO:0133; BCSO:0174; BCSO:0181"
- Proposed: Add BCSO:0144 Precondition, BCSO:0145 Contraindication and BCSO:0183 Permission gate.
- Rationale: P007's Preconditions and HardContraindication terms are these classes' whole job; the gate is where P007 is evaluated. Records: BCSO:0133; BCSO:0144; BCSO:0145; BCSO:0183.
- Impact: Three records gain a required P007 binding.
- Compatibility: additive (new required bindings)

### C008 · P1 · P008; BCSO:0211; new Obligation
- Current: UBSRL_predicates_v2.2.csv P008 source_basis: "BCSO:0211"
- Proposed: Add the new Obligation class (C051) and keep BCSO:0211 as its subclass.
- Rationale: P008 covers all critical triggered obligations (clinical and translation), but the only obligation class is Validation obligation. Clinical obligations (escalation deadlines, care-plan contingencies) have no type, so P008 can return TRUE while they are open. Records: BCSO:0174; BCSO:0193; BCSO:0211.
- Impact: P008 binding set; care-plan and authority records gain an obligation link.
- Compatibility: additive (depends on new class)

### C009 · P2 · P009
- Current: UBSRL_predicates_v2.2.csv P009 source_basis: "BCSO:0165; BCSO:0235; BCSO:0044"
- Proposed: Add BCSO:0226 Persistence and BCSO:0161 Residual deficit (the quantity read by ResidualDeficitAcceptable; see C068).
- Rationale: P009 depends on a persistence test and a residual-deficit test but names neither class. Records: BCSO:0094; BCSO:0161; BCSO:0226.
- Impact: Two records gain a required P009 binding.
- Compatibility: additive (new required bindings)

### C011 · P2 · P010
- Current: UBSRL_predicates_v2.2.csv P010 source_basis: "BCSO:0157; BCSO:0235"
- Proposed: Replace with: BCSO:0235; BCSO:0171; BCSO:0094; BCSO:0095. Drop BCSO:0157.
- Rationale: Apparent recovery is a property of a state, not of the recovery process. Recovery debt is the clearest input and residual dysfunction and manifestation are named in the predicate text but not listed. Records: BCSO:0094; BCSO:0095; BCSO:0157; BCSO:0171.
- Impact: 0157 loses its required P010 role; three records gain one.
- Compatibility: breaking (removes a required binding)

### C012 · P2 · P012
- Current: UBSRL_predicates_v2.2.csv P012 source_basis: "BCSO:0205; BCSO:0211"
- Proposed: Add BCSO:0212 Counterexample, BCSO:0213 Boundary condition and BCSO:0217 Mechanism-preserving mapping.
- Rationale: P012 reads counterexamples and boundary conditions by name and polices mechanism-preserving mappings most, but lists none of them. Records: BCSO:0212; BCSO:0213; BCSO:0217.
- Impact: Three records gain a required P012 binding.
- Compatibility: additive (new required bindings)

### C013 · P2 · P013; P014
- Current: UBSRL_predicates_v2.2.csv P013 source_basis: "BCSO:0182"; UBSRL_predicates_v2.2.csv P014 source_basis: "BCSO:0182"
- Proposed: Add to both: BCSO:0109 Provenance record, BCSO:0204 Clinical-to-administrative trace, BCSO:0218 Translation provenance, BCSO:0298 Rollback.
- Rationale: Replay and version closure depend on data provenance, administrative traces, mapping versions and rollback, not on the audit trail alone. Records: BCSO:0109; BCSO:0182; BCSO:0204; BCSO:0218; BCSO:0298.
- Impact: Four records gain required P013/P014 bindings.
- Compatibility: additive (new required bindings)

### C014 · P2 · P015
- Current: UBSRL_predicates_v2.2.csv P015 source_basis: "BCSO:0205"
- Proposed: Add BCSO:0214 Translation loss.
- Rationale: P015 exists to police translation loss, but the checker does not require 0214 to bind it. Records: BCSO:0214.
- Impact: 0214 must bind P015.
- Compatibility: additive (new required binding)

### C015 · P2 · P016
- Current: UBSRL_predicates_v2.2.csv P016 source_basis: "BCSO:0174; BCSO:0181"
- Proposed: Add BCSO:0183 Permission gate.
- Rationale: Abstention is enforced at the gate, which P016 does not name. Records: BCSO:0183.
- Impact: 0183 must bind P016.
- Compatibility: additive (new required binding)

### C016 · P2 · P017
- Current: UBSRL_predicates_v2.2.csv P017 source_basis: "BCSO:0150; BCSO:0114"
- Proposed: Add BCSO:0115 Differential set, BCSO:0132 Diagnostic revision, BCSO:0147 Expected response and BCSO:0227 Latency.
- Rationale: P017 reopens 'the maintained differential' after a response outside 'the expected temporal window'; the classes holding those terms are not listed. Records: BCSO:0114; BCSO:0115; BCSO:0132; BCSO:0147; BCSO:0227.
- Impact: Four records gain a required P017 binding.
- Compatibility: additive (new required bindings)

### C018 · P2 · P018
- Current: UBSRL_predicates_v2.2.csv P018 source_basis: "BCSO:0133; BCSO:0114"
- Proposed: Add BCSO:0130 Decision threshold, BCSO:0139 Intervention target and BCSO:0140 Intervention rationale.
- Rationale: P018's terms (target, rationale, threshold) are these classes; only intervention and mechanism hypothesis are listed. Records: BCSO:0130; BCSO:0139; BCSO:0140.
- Impact: Three records gain a required P018 binding.
- Compatibility: additive (new required bindings)

### C019 · P2 · P001; P002; P003; P004; P005; P006; P008; P009; P010; P011; P012; P016; P017; P018; BCSO:0209
- Current: (none: not in RC-2.2)
- Proposed: Add BCSO:0209 Domain profile to the source basis of every predicate that takes a Profile argument.
- Rationale: Domain profile is the argument of most predicates but is named in none, so nothing makes a profile record state its predicate roles. Records: BCSO:0209.
- Impact: 0209 binds every Profile predicate.
- Compatibility: additive (new required bindings)

## Definition text (predicates and classes)

### C002 · P1 · P002; BCSO:0057; BCSO:0078; BCSO:0136
- Current: UBSRL_predicates_v2.2.csv P002 definition: "FunctionWithinTarget(Z_t,Profile) AND DeficitPersists(Z_t) AND CompensationActive(Z_t)."
- Proposed: Define the two open terms. DeficitPersists(Z_t): a declared Dysfunction (BCSO:0078) or Resource deficit (BCSO:0057) that the compensation offsets is still present; the profile states which. CompensationActive(Z_t): internal compensation (BCSO:0065) is active; external support (BCSO:0136) does not count unless the profile says so.
- Rationale: Records read 'deficit' two ways (dysfunction vs resource shortfall) and disagree on whether a transfusion counts as compensation. The two readings give different TRUE/FALSE values for the same state. Records: BCSO:0057; BCSO:0078; BCSO:0136.
- Impact: P002, and P003 which calls P002; profiles must declare the deficit kind and the support rule.
- Compatibility: breaking (evaluation can change)

### C003 · P1 · P003; BCSO:0042; BCSO:0074
- Current: UBSRL_predicates_v2.2.csv P003 definition: "Compensated(Z_t,Profile) AND ControlEffortAboveBaseline(Z_t) AND (ReserveBelowFloor(Z_t) OR BurdenAboveCeiling(Z_t) OR AdverseSustainabilityTrend(Z_t))."
- Proposed: Append: "ControlEffortAboveBaseline is assessed on profile-named channels, not a single proxy. A fall in an effort proxy at a step where Decompensated(Z_t-1, Z_t, Profile) is TRUE SHALL NOT be read as strain resolving."
- Rationale: Case test: heart rate was the effort proxy; at phase II (t = 35 min) it fell to 11 percent and P003 flipped to FALSE while the patient decompensated. Nothing in P003 stops strain from 'ending' by failure. Several records forbid heart rate as a sole signal for the same reason. Records: BCSO:0065; BCSO:0073; BCSO:0074; BCSO:0153; BCSO:0154; BCSO:0273; case_baroreflex_hemorrhage t=35.
- Impact: P003 output at decompensation; case test expectations; stopping and escalation rules that read P003.
- Compatibility: breaking (outputs change at phase II)

### C010 · P1 · P009; BCSO:0235
- Current: BCSO_classes_v2.2.csv BCSO:0235 definition: "A state satisfying declared recovery criteria, reserve adequacy, acceptable burden, residual-deficit limits, and persistence requirements."; UBSRL_predicates_v2.2.csv P009 definition: "Viable throughout the declared persistence horizon AND RecoveryCriteriaMet AND ReserveAdequate AND CompensationWithinSustainableBand AND BurdenAcceptable AND ResidualDeficitAcceptable AND ObligationsResolved AND Safety AND Robustness."
- Proposed: Make the class and predicate list the same conditions. Proposed BCSO:0235 text: "A state satisfying declared recovery criteria, reserve adequacy, acceptable burden, residual-deficit limits and persistence requirements, while viable throughout, with compensation within a sustainable band, critical obligations resolved, and safety and robustness criteria met."
- Rationale: The class lists 5 conditions; P009 adds viability throughout, sustainable compensation, obligations, safety and robustness. A state can be a Recovered state by definition while P009 is FALSE. Records: BCSO:0235; BCSO:0226.
- Impact: BCSO:0235 membership narrows; records that test 'recovered' by the class definition.
- Compatibility: breaking (class membership narrows)

### C017 · P1 · P018; BCSO:0130
- Current: UBSRL_predicates_v2.2.csv P018 definition: "The intervention target and rationale are explicitly linked to a maintained mechanism or policy relation whose evidence and action threshold satisfy the profile; proxy improvement alone is insufficient."
- Proposed: Replace "action threshold" with "decision threshold (BCSO:0130)".
- Rationale: "Action threshold" is not a class. Records read it as 0130 by judgment; an evaluator has nothing to resolve the term against. Records: BCSO:0130.
- Impact: P018 text only; evaluation unchanged where profiles already read it as 0130.
- Compatibility: clarifying (no change for current records)

### C037 · P1 · BCSO:0129; BCSO:0121; BCSO:0272
- Current: BCSO_classes_v2.2.csv BCSO:0129 definition: "Probability or structured likelihood of an adverse outcome within a stated horizon and context, optionally including consequence magnitude."
- Proposed: "Probability of an adverse outcome within a stated horizon and context. A probability-weighted consequence measure is held as a declared form of risk and must say so." Drop "structured likelihood".
- Rationale: One class holds two incompatible quantities (probability, and probability times consequence). Compared against a risk tolerance or threshold declared in the other form, the decision is wrong. "Likelihood" also clashes with BCSO:0121 in the statistical sense. Records: BCSO:0121; BCSO:0126; BCSO:0129; BCSO:0272.
- Impact: Risk records and thresholds must declare the form; Recurrence risk 0163 inherits.
- Compatibility: breaking (definition narrows)

### C038 · P2 · BCSO:0168
- Current: BCSO_classes_v2.2.csv BCSO:0168 definition: "Return of manifestations or dysfunction associated with persistence/reactivation of the same modeled condition after improvement."
- Proposed: Replace "after improvement" with "after a period meeting declared recovery or remission criteria".
- Rationale: The subclass loosens its parent Recurrence's condition. Records: BCSO:0168.
- Impact: 0168 membership aligns with P011.
- Compatibility: breaking (definition narrows)

### C039 · P2 · BCSO:0173
- Current: BCSO_classes_v2.2.csv BCSO:0173 definition: "A context-dependent function, responsibility, or participation that can be borne or realized by an agent within a declared process, organization, or governance context."
- Proposed: "A context-dependent responsibility or position that can be borne by an agent or entity within a declared process, organization or governance context, and is realized through participation in processes."
- Rationale: Function is intrinsic and participation is a relation, so two of the three alternatives do not fit under Specifically dependent continuant. Needed before C030 and C031. Records: BCSO:0013; BCSO:0172; BCSO:0173.
- Impact: Role and its new subclasses.
- Compatibility: breaking (definition narrows)

### C040 · P2 · BCSO:0205
- Current: BCSO_classes_v2.2.csv BCSO:0205 definition: "Explicit assertion relating a bioclinical source construct to a domain- neutral or target-domain construct."
- Proposed: "Explicit assertion relating a source construct (bioclinical or domain-neutral) to a construct in another domain or in domain-neutral form."
- Rationale: Field 14 in every record maps domain-neutral classes to non-biological instances, which the current definition excludes. Records: BCSO:0205.
- Impact: Field 14 statements become translation mappings; P012/P015 scope.
- Compatibility: additive (definition widens)

### C041 · P2 · BCSO:0206
- Current: BCSO_classes_v2.2.csv BCSO:0206 definition: "Declared semantic category of a translation mapping, such as identity, equivalence, subclass, structural, functional, control, causal, or heuristic."
- Proposed: Use the value names of Mapping_kinds_v2.2.csv: identity/reuse, equivalence, subclass, structural, functional, control, causal/mechanistic, heuristic.
- Rationale: The definition says "identity" and "causal"; the kinds file says "identity/reuse" and "causal/mechanistic". Machine values must match. Records: BCSO:0206.
- Impact: Mapping type values.
- Compatibility: clarifying

### C042 · P2 · BCSO:0178
- Current: BCSO_classes_v2.2.csv BCSO:0178 definition: "Transfer of responsibility together with sufficient state, evidence, uncertainty, obligations, and provenance for the receiving agent to continue safely."
- Proposed: "Transfer of responsibility for a declared scope from one agent to another, with the state, evidence, uncertainty, obligations and provenance transferred." Sufficiency is judged against A24.
- Rationale: With sufficiency in the definition, an insufficient handoff is not a Handoff, while A24 is a SHOULD. A runtime needs to classify a deficient transfer as a handoff that failed A24. Records: BCSO:0178.
- Impact: Handoff membership widens; A24 checks apply to it.
- Compatibility: additive (definition widens)

### C043 · P2 · BCSO:0182
- Current: BCSO_classes_v2.2.csv BCSO:0182 definition: "Ordered, tamper-evident or otherwise reconstructable record of relevant state, evidence, decisions, actions, actors, and timestamps."
- Proposed: "Ordered, tamper-evident record ..." (drop "or otherwise reconstructable"). A reconstructable but mutable log is a Provenance record, not an Audit trail.
- Rationale: A mutable log with backups qualifies today, which is weaker than P013 ReplayValid needs. Records: BCSO:0182.
- Impact: P013/P014 inputs; some logs drop to Provenance record.
- Compatibility: breaking (definition narrows)

### C044 · P2 · BCSO:0181
- Current: BCSO_classes_v2.2.csv BCSO:0181 definition: "A condition that must remain true across permitted system states or transitions except under explicitly modeled emergency rules."
- Proposed: "A condition over declared system states, transitions and operating modes that must remain true in every permitted state or transition. Emergency rules are modelled as modes in the state."
- Rationale: "Except under explicitly modeled emergency rules" makes it not an invariant unless the mode is part of the state. The definition also does not say whether it ranges over states or transitions. Records: BCSO:0181.
- Impact: P001, P007, P016 read invariants; profiles must model modes.
- Compatibility: breaking (wording of a core class)

### C045 · P2 · BCSO:0128
- Current: BCSO_classes_v2.2.csv BCSO:0128 definition: "Prediction or distribution over future states/outcomes conditional on current state, mechanism, context, and intervention assumptions."
- Proposed: Add: "The prognosis declares whether it is under usual care or under a stated intervention; only the latter is a counterfactual prediction."
- Rationale: Most prognostic models are not causal and do not support the counterfactual reading the definition implies. Records: BCSO:0128.
- Impact: Prognosis records gain a required attribute.
- Compatibility: additive

### C046 · P2 · BCSO:0272
- Current: BCSO_classes_v2.2.csv BCSO:0272 definition: "A declared acceptable range or attitude toward uncertainty, probability, and consequence for a decision context."
- Proposed: Add: "An instance declares whether it holds an acceptable range (a constraint) or an attitude (utility curvature)."
- Rationale: Two different objects share the class and validate differently. Records: BCSO:0272.
- Impact: Risk tolerance records gain a required attribute.
- Compatibility: additive

### C047 · P3 · BCSO:0158
- Current: BCSO_classes_v2.2.csv BCSO:0158 definition: "Reduction or disappearance of defined manifestations of a condition without necessarily asserting elimination of the underlying mechanism."
- Proposed: "A state in which defined manifestations of a condition are reduced or absent, without asserting that the underlying mechanism is eliminated."
- Rationale: The definition describes a change while the parent is a state. Records: BCSO:0158.
- Impact: Wording only.
- Compatibility: clarifying

### C048 · P3 · BCSO:0156
- Current: BCSO_classes_v2.2.csv BCSO:0156 definition: "A bounded system state in which prespecified deterioration has ceased and critical variables remain within a declared admissible region for a defined interval."
- Proposed: Keep the definition; consider the label "Stabilized state".
- Rationale: The label names a process but the class is a state, inviting misclassification. Records: BCSO:0156.
- Impact: Label only.
- Compatibility: breaking if relabelled

### C049 · P3 · BCSO:0106
- Current: BCSO_classes_v2.2.csv BCSO:0106 definition: "Condition in which evidence items support incompatible or materially inconsistent propositions."
- Proposed: "A recorded assessment that evidence items support incompatible or materially inconsistent propositions."
- Rationale: "Condition" conflicts with the parent Information content entity. Records: BCSO:0106.
- Impact: Wording only.
- Compatibility: clarifying

### C050 · P3 · BCSO:0172
- Current: BCSO_classes_v2.2.csv BCSO:0172 definition: "A person, organization, software agent, device, or composite entity capable of performing an action, making an assertion, or executing a delegated process."
- Proposed: Add: "Accountability for the actions of a device or software agent rests with a delegating human or organizational agent."
- Rationale: The definition makes an infusion pump an agent with no accountability path. Records: BCSO:0172.
- Impact: Wording; governance checks on device actions.
- Compatibility: additive

## Parents

### C020 · P2 · BCSO:0075
- Current: BCSO_classes_v2.2.csv BCSO:0075 parent: "Process"
- Proposed: Parent: Adaptation (BCSO:0064).
- Rationale: The definition says "adaptation that becomes harmful". Under Process it inherits nothing from Adaptation. Records: BCSO:0075.
- Impact: is_a closure of 0075; graph edge.
- Compatibility: breaking (is_a changes)

### C021 · P2 · BCSO:0142; BCSO:0222
- Current: BCSO_classes_v2.2.csv BCSO:0142 parent: "Temporal specification"
- Proposed: Parent: Duration (BCSO:0222).
- Rationale: Intervention duration is a duration; the registered class exists but the parent points at an unregistered label. Records: BCSO:0142; BCSO:0222.
- Impact: is_a closure of 0142.
- Compatibility: breaking (is_a changes)

### C022 · P2 · BCSO:0080
- Current: BCSO_classes_v2.2.csv BCSO:0080 parent: "System state"
- Proposed: Parent: Dysfunction (BCSO:0078).
- Rationale: The definition says "dysfunctional state"; inheritance from Dysfunction is implied but not declared. Records: BCSO:0080.
- Impact: is_a closure of 0080; 0080 inherits Dysfunction's reference requirement.
- Compatibility: breaking (is_a changes)

### C023 · P2 · BCSO:0294
- Current: BCSO_classes_v2.2.csv BCSO:0294 parent: "Adaptation"
- Proposed: Parent: Process.
- Rationale: Adaptation requires improved fit of the focal system; strategic adaptation is another agent's change and need not improve the focal system. Records: BCSO:0294.
- Impact: is_a closure of 0294.
- Compatibility: breaking (is_a changes)

### C024 · P2 · BCSO:0159
- Current: BCSO_classes_v2.2.csv BCSO:0159 parent: "Process"
- Proposed: Parent: Intervention (BCSO:0133).
- Rationale: Rehabilitation has goals, dose and agents, but under Process it does not inherit A16-A19; the record binds A16 by hand. Records: BCSO:0159.
- Impact: 0159 inherits intervention constraints.
- Compatibility: breaking (is_a changes)

### C025 · P2 · BCSO:0098; BCSO:0148
- Current: BCSO_classes_v2.2.csv BCSO:0098 parent: "Observation"; BCSO_classes_v2.2.csv BCSO:0148 parent: "Observation"
- Proposed: Parent: Observation record (BCSO:0096).
- Rationale: "Observation" is not a class. It could mean the record (information artifact) or the act (process); the two readings give different types. Both definitions describe interpreted results. Records: BCSO:0098.
- Impact: is_a closure of 0098, 0148 and subclasses 0189, 0190.
- Compatibility: breaking (is_a changes)

### C026 · P2 · BCSO:0203
- Current: BCSO_classes_v2.2.csv BCSO:0203 parent: "Outcome"
- Proposed: Parent: Outcome realization (BCSO:0233).
- Rationale: "Outcome" is not a class; the record uses a maps to link as a stand-in. Records: BCSO:0203.
- Impact: is_a closure; the maps to link in 0203 can be removed.
- Compatibility: breaking (is_a changes)

### C027 · P2 · BCSO:0188
- Current: BCSO_classes_v2.2.csv BCSO:0188 parent: "Pathological state or health state"
- Proposed: Parent: System state (BCSO:0016).
- Rationale: The disjunction does not resolve inside BCSO; Pathological state covers only half of it, hence a maps to stand-in. Records: BCSO:0188; BCSO:0080.
- Impact: is_a closure; maps to link in 0188 removed.
- Compatibility: breaking (is_a changes)

### C028 · P2 · BCSO:0018; BCSO:0192
- Current: BCSO_classes_v2.2.csv BCSO:0018 parent: "System state specification"; BCSO_classes_v2.2.csv BCSO:0192 parent: "Target state specification"
- Proposed: Use one label for both: System state specification.
- Rationale: The two parents are near-synonyms that the registry does not reconcile. Records: BCSO:0192.
- Impact: Care goal and Target state share a parent.
- Compatibility: breaking (label change for 0192)

### C029 · P2 · BCSO:0183
- Current: BCSO_classes_v2.2.csv BCSO:0183 parent: "Control relation"
- Proposed: Parent: Mechanism (BCSO:0116), as for Defense mechanism BCSO:0295.
- Rationale: "Control relation" is not a class, and the definition calls the gate a control that prevents action: a mechanism realized by a component, not a relation. Records: BCSO:0183.
- Impact: is_a closure of 0183.
- Compatibility: breaking (is_a changes)

### C030 · P2 · BCSO:0046; BCSO:0062; BCSO:0083; BCSO:0084; BCSO:0086; BCSO:0139; BCSO:0238; BCSO:0291
- Current: BCSO_classes_v2.2.csv BCSO:0046 parent: "Entity"; BCSO_classes_v2.2.csv BCSO:0062 parent: "Entity or process"; BCSO_classes_v2.2.csv BCSO:0083 parent: "Entity or process"; BCSO_classes_v2.2.csv BCSO:0084 parent: "Entity or quality"; BCSO_classes_v2.2.csv BCSO:0086 parent: "Entity or process"; BCSO_classes_v2.2.csv BCSO:0139 parent: "Entity, process, or relation"; BCSO_classes_v2.2.csv BCSO:0238 parent: "Entity"; BCSO_classes_v2.2.csv BCSO:0291 parent: "Agent"
- Proposed: Parent: Role (BCSO:0173) for all eight. The bearer is linked with bears role (C097, BCSOR:110).
- Rationale: Each is something an entity or process is relative to a system or act, not a kind (the same organization is a threat actor for one system only; the same entity is a feature of interest in one act only). Three use the disjunction 'Entity or process', and 0084 differs from 0083 without reason. Records: BCSO:0046; BCSO:0062; BCSO:0083; BCSO:0084; BCSO:0086; BCSO:0139; BCSO:0238; BCSO:0291.
- Impact: is_a closure of 8 classes; bearer links move to bears role.
- Compatibility: breaking (is_a changes)

### C031 · P2 · BCSO:0251-BCSO:0257
- Current: BCSO_classes_v2.2.csv BCSO:0252 parent: "Causal variable"; BCSO_classes_v2.2.csv BCSO:0253 parent: "Causal variable"; BCSO_classes_v2.2.csv BCSO:0254 parent: "Causal variable"; BCSO_classes_v2.2.csv BCSO:0255 parent: "Causal variable"; BCSO_classes_v2.2.csv BCSO:0256 parent: "Causal variable"; BCSO_classes_v2.2.csv BCSO:0257 parent: "Causal variable"
- Proposed: Parent: Role (BCSO:0173) for 0252-0257, asserted relative to a causal model. Keep Causal variable (0251) as the bearer type. Pair with C110 (BCSOR:084 range).
- Rationale: A48 says these roles SHALL NOT be timeless intrinsic types, but RC-2.2 freezes them as subclasses of Causal variable. Collider status is path-relative and cannot be a subclass. Records: BCSO:0251; BCSO:0252; BCSO:0253; BCSO:0254; BCSO:0255; BCSO:0256; BCSO:0257.
- Impact: is_a closure of 6 classes; BCSOR:084 links.
- Compatibility: breaking (is_a changes)

### C032 · P2 · BCSO:0079; BCSO:0087; BCSO:0088; BCSO:0089; BCSO:0092
- Current: BCSO_classes_v2.2.csv BCSO:0079 parent: "Information content entity"; BCSO_classes_v2.2.csv BCSO:0087 definition: "Failure condition present but not yet directly manifested under current demand or observation."; BCSO_classes_v2.2.csv BCSO:0089 definition: "Persistent failure state extending across a domain-defined interval, often with adaptation or compensation."; BCSO_classes_v2.2.csv BCSO:0092 definition: "Multiple failures produced by a shared upstream cause or dependency."
- Proposed: Keep Failure mode as a description. Either (a) re-parent 0087, 0088, 0089 and 0092 to Dysfunction (BCSO:0078), or (b) reword each as "A failure mode in which ...". Option (b) keeps the hierarchy; recommended.
- Rationale: The parent is an information content entity but the children are defined as conditions, states and occurring failures. The hierarchy mixes descriptions with occurrences. Records: BCSO:0079; BCSO:0087; BCSO:0088; BCSO:0089; BCSO:0092.
- Impact: Option (a): is_a closure of 4 classes. Option (b): 4 definitions.
- Compatibility: breaking either way

### C033 · P2 · Upper-level parent labels (0014, 0017, 0037, 0038, 0085, 0095, 0116, 0162, 0185, 0210, 0220, 0221, 0233, 0297 and others)
- Current: BCSO_classes_v2.2.csv BCSO:0037 parent: "Control process"; BCSO_classes_v2.2.csv BCSO:0095 parent: "Dependent continuant or process"; BCSO_classes_v2.2.csv BCSO:0116 parent: "Process or relational structure"; BCSO_classes_v2.2.csv BCSO:0210 parent: "Entity or process"
- Proposed: Publish an upper-level parent file listing every parent label that is not one of the 300 (Entity, Process, Quality, Event, Temporal specification, Temporal boundary, Control process, Process aggregate, ...), each with a one-line definition. Disjunctive parents (0017, 0095, 0116, 0210, 0233) are declared as named unions with a membership rule.
- Rationale: Records found parents that are neither classes nor declared upper-level nodes (Control process, Temporal boundary, Event, Process aggregate) and disjunctions that cannot be type-checked. Records: BCSO:0014; BCSO:0017; BCSO:0037; BCSO:0085; BCSO:0095; BCSO:0116; BCSO:0185; BCSO:0210; BCSO:0220; BCSO:0221; BCSO:0233.
- Impact: Graph upper nodes gain definitions; validators can type-check parents.
- Compatibility: additive

### C034 · P2 · BCSO:0102; BCSO:0125; BCSO:0208; BCSO:0214; BCSO:0250
- Current: BCSO_classes_v2.2.csv BCSO:0102 parent: "Quality"; BCSO_classes_v2.2.csv BCSO:0125 parent: "Quality"; BCSO_classes_v2.2.csv BCSO:0208 parent: "Quality"
- Proposed: In the upper-level parent file, state that a Quality may inhere in an information content entity or in a pair (relational quality). No re-parenting.
- Rationale: These Qualities inhere in assertions, assessments or source-target pairs, not in a single material bearer. Records: BCSO:0102; BCSO:0125; BCSO:0208; BCSO:0214; BCSO:0250.
- Impact: Upper-level file only.
- Compatibility: additive

### C035 · P2 · BCSO:0288
- Current: BCSO_classes_v2.2.csv BCSO:0288 parent: "Entity or process"
- Proposed: Parent: Disposition.
- Rationale: A hazard is defined by a potential; a source that loses the potential stops being a hazard while staying the same entity. 'Entity or process' is a union. Records: BCSO:0288.
- Impact: is_a closure of 0288.
- Compatibility: breaking (is_a changes)

### C036 · P3 · BCSO:0228
- Current: BCSO_classes_v2.2.csv BCSO:0228 parent: "Temporal quality"
- Proposed: Parent: Quality, as for Rate of change 0224 and Persistence 0226.
- Rationale: "Temporal quality" is not a class and differs from sibling temporal qualities without stated reason. Records: BCSO:0228.
- Impact: is_a closure of 0228.
- Compatibility: breaking (is_a changes)

## New classes

### C051 · P1 · new Obligation; BCSO:0211; P008
- Current: (none: not in RC-2.2)
- Proposed: Add Obligation, parent Requirement (BCSO:0180): "A triggered duty assigned to an agent or role, with a deadline or condition for completion, cancellation or supersession." Re-parent BCSO:0211 under it.
- Rationale: P008 is about all critical obligations; only validation obligations have a class. Mandates (0174) and plan contingencies (0193) create obligations with no type. Records: BCSO:0174; BCSO:0193; BCSO:0211.
- Impact: P008 source basis; 0211 parent; care-plan and authority records.
- Compatibility: additive

### C052 · P1 · new Implementation failure; P017
- Current: (none: not in RC-2.2)
- Proposed: Add Implementation failure, parent Process: "Failure to deliver an intervention at the specified dose, timing, route or duration, so that its response cannot be assessed." Add it to P017's source basis.
- Rationale: P017 names implementation failure as a trigger and Nonresponse excludes it by requiring adequate exposure, but no class holds it; the trigger cannot be evaluated. Records: BCSO:0132; BCSO:0150.
- Impact: P017 source basis; Nonresponse records link to it.
- Compatibility: additive

### C053 · P2 · new Proposition; BCSO:0113
- Current: (none: not in RC-2.2)
- Proposed: Add Proposition, parent Information content entity. Re-parent Hypothesis (BCSO:0113) under it.
- Rationale: BCSOR:029/030 ranges name "Proposition" and evidence bears on measurement claims and mappings, not only hypotheses. Records: BCSO:0100.
- Impact: BCSOR:029/030 range resolves; 0113 parent.
- Compatibility: additive

### C054 · P2 · new Belief state; BCSO:0122; BCSO:0123
- Current: (none: not in RC-2.2)
- Proposed: Add Belief state, parent Information content entity. Re-parent Prior belief and Posterior belief under it, read as roles relative to an evidence item.
- Rationale: Both definitions use "belief state", which is undefined; BCSOR:034's range names it too. One object is prior and posterior at different references. Records: BCSO:0122; BCSO:0123.
- Impact: BCSOR:034 range resolves; 0122/0123 parents.
- Compatibility: additive

### C055 · P2 · new Vulnerability; BCSO:0290; BCSO:0292
- Current: (none: not in RC-2.2)
- Proposed: Add Vulnerability, parent Disposition: "A property of a system, interface or process that a threat can exploit to produce harm."
- Rationale: Threat and Attack surface are defined through vulnerability, which has no class. Records: BCSO:0290; BCSO:0292.
- Impact: Threat and Attack surface records link to it.
- Compatibility: additive

### C056 · P2 · new Resource loss; BCSO:0055
- Current: (none: not in RC-2.2)
- Proposed: Add Resource loss, parent Process: "Loss of a resource across the system boundary (bleeding, leak, theft), distinct from consumption by system activity."
- Rationale: Consumption merges use and loss, which have different treatments; haemorrhage is the running exemplar. Records: BCSO:0049; BCSO:0055.
- Impact: Consumption and haemorrhage records; BCSOR:023 depletes applies.
- Compatibility: additive

### C057 · P2 · new Remission criterion; P011
- Current: (none: not in RC-2.2)
- Proposed: Add Remission criterion, parent Information content entity, sibling of Recovery criterion (BCSO:0165).
- Rationale: P011 and Recurrence admit remission criteria but only recovery has a class, so remission is linked as recovery (meets recovery criterion), which over-reads it. Records: BCSO:0158; BCSO:0162; BCSO:0165.
- Impact: P011 inputs; Remission records.
- Compatibility: additive

### C058 · P2 · new Unauthorized deviation; BCSO:0176
- Current: (none: not in RC-2.2)
- Proposed: Add Unauthorized deviation, parent Process: "A departure from a recommendation or default without recorded authority or preserved provenance."
- Rationale: Such departures are not an Override and have no class, so they cannot be escalated. Records: BCSO:0176.
- Impact: Override and escalation records.
- Compatibility: additive

### C059 · P3 · new Damage; BCSO:0081; BCSO:0062
- Current: (none: not in RC-2.2)
- Proposed: Add Damage, parent Quality: "Structural alteration of a component that may or may not impair function."
- Rationale: Stressor and Pathological process use "damage", which no class defines; damage is not dysfunction. Records: BCSO:0062; BCSO:0081.
- Impact: Two definitions resolve.
- Compatibility: additive

## Overlap resolution

### C060 · P2 · BCSO:0135; BCSO:0136
- Current: BCSO_classes_v2.2.csv BCSO:0135 definition: "An intervention intended to remove, reverse, compensate for, or contain an identified dysfunction or mechanism."; BCSO_classes_v2.2.csv BCSO:0136 definition: "An intervention intended to preserve function or viability while an underlying mechanism is unresolved or recovery proceeds."
- Proposed: Drop "compensate for" from 0135. Corrective: the deficit or mechanism is the declared target and is removed or fixed. Supportive: function is held while the mechanism continues.
- Rationale: One action (a transfusion replacing ongoing loss) can be either; A07 is blurred. Records: BCSO:0133; BCSO:0135; BCSO:0136.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: breaking (definitions change)

### C061 · P2 · BCSO:0296; BCSO:0135; BCSO:0295
- Current: BCSO_classes_v2.2.csv BCSO:0296 definition: "An intervention that limits propagation, exposure, authority, or consequence while preserving defined safe function where possible."; BCSO_classes_v2.2.csv BCSO:0135 definition: "An intervention intended to remove, reverse, compensate for, or contain an identified dysfunction or mechanism."; BCSO_classes_v2.2.csv BCSO:0295 definition: "A causal process or control structure that detects, resists, contains, or mitigates a threat or hazard."
- Proposed: Drop "or contain" from 0135. Containment is a deliberate intervention; Defense mechanism is intrinsic to the system.
- Rationale: Corrective intervention includes contain while Containment is a sibling; Defense mechanism verbs overlap Containment. Records: BCSO:0135; BCSO:0295; BCSO:0296.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: breaking (definitions change)

### C062 · P3 · BCSO:0090; BCSO:0155
- Current: BCSO_classes_v2.2.csv BCSO:0090 definition: "Directional worsening or expansion of a dysfunctional process across time, structure, or severity."; BCSO_classes_v2.2.csv BCSO:0155 definition: "State change in which function, safety margin, reserve, stability, or prognosis worsens according to defined criteria."
- Proposed: Progression is a sustained process; Deterioration is one transition under criteria. A progression may contain deterioration transitions.
- Rationale: Both describe worsening; RC-2.2 does not separate them. Records: BCSO:0090.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C063 · P2 · BCSO:0093; BCSO:0170; BCSO:0149
- Current: BCSO_classes_v2.2.csv BCSO:0093 definition: "Dysfunction arising downstream of another primary mechanism, condition, or intervention."; BCSO_classes_v2.2.csv BCSO:0170 definition: "An additional adverse realized condition, event, or failure arising from the primary condition, intervention, or their interaction."; BCSO_classes_v2.2.csv BCSO:0149 definition: "A harmful or undesirable realized state, event, or process caused or plausibly caused by an intervention or exposure under a declared causal-evidence status."
- Proposed: Adverse effect: attributed to an intervention or exposure. Complication: arising from the primary condition or an interaction. Secondary dysfunction: the dysfunction-state reading of either. When an intervention causes a complication, Adverse effect takes precedence.
- Rationale: No precedence rule; records separate them by judgment. Records: BCSO:0093; BCSO:0149; BCSO:0170.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: breaking (definitions change)

### C064 · P2 · BCSO:0179; BCSO:0273; BCSO:0274
- Current: BCSO_classes_v2.2.csv BCSO:0179 definition: "Normative rule or set of rules governing permissible action, priority, access, or required process."; BCSO_classes_v2.2.csv BCSO:0273 definition: "A rule mapping declared evidence, state, objectives, and constraints to a choice or action recommendation."; BCSO_classes_v2.2.csv BCSO:0274 definition: "A state- and context-dependent strategy governing repeated or sequential decisions over time."
- Proposed: Policy permits or forbids. Decision rule maps inputs to a recommendation for one choice. Decision policy is a strategy over sequential decisions. Rules and decision policies are governed by a Policy.
- Rationale: Names and content overlap with no criterion. Records: BCSO:0179; BCSO:0273; BCSO:0274.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: breaking (definitions change)

### C065 · P2 · BCSO:0287; BCSO:0074
- Current: BCSO_classes_v2.2.csv BCSO:0287 definition: "A qualitative transition between dynamically distinct operating regimes or attractor regions."; BCSO_classes_v2.2.csv BCSO:0074 definition: "Transition in which compensatory mechanisms can no longer maintain required function or viable state."
- Proposed: A decompensation is also a regime shift when the post-transition regime is dynamically distinct (for example baroreflex phase II); the record declares which.
- Rationale: RC-2.2 does not say when decompensation is a regime shift; the case test needs it. Records: BCSO:0074; BCSO:0287.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: breaking (definitions change)

### C066 · P2 · BCSO:0051; BCSO:0067; BCSO:0050; BCSO:0059
- Current: BCSO_classes_v2.2.csv BCSO:0051 definition: "Reserve specifically available to absorb recovery demands, restore state, or repair accumulated burden after perturbation."; BCSO_classes_v2.2.csv BCSO:0067 definition: "Maximum sustainable magnitude or duration of compensatory response available under stated conditions."; BCSO_classes_v2.2.csv BCSO:0059 definition: "Uncommitted capacity or timing margin that can absorb variability without immediate functional loss."
- Proposed: Compensatory capacity is bounded by accessible reserve capacity. Recovery reserve and compensatory capacity draw on the same pool, declared per profile. Slack is passive and uncommitted; reserve is mobilized.
- Rationale: Physiological overlap with no stated relation; P003/P005 read both. Records: BCSO:0050; BCSO:0051; BCSO:0059; BCSO:0067.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: breaking (definitions change)

### C067 · P2 · BCSO:0126; BCSO:0129
- Current: BCSO_classes_v2.2.csv BCSO:0126 definition: "Magnitude or extent of dysfunction, burden, risk, or functional impairment under a declared scale."
- Proposed: Drop "risk" from 0126. A predicted mortality is a risk estimate, not a severity scale.
- Rationale: Severity includes risk; a profile cannot tell which a score is. Records: BCSO:0126; BCSO:0129.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: breaking (definitions change)

### C068 · P2 · BCSO:0094; BCSO:0161
- Current: BCSO_classes_v2.2.csv BCSO:0094 definition: "Persistent dysfunction remaining after the primary process has stabilized or partially recovered."; BCSO_classes_v2.2.csv BCSO:0161 definition: "Persistent loss or limitation remaining after a recovery process."
- Proposed: Residual dysfunction (0094) is the state; Residual deficit (0161) is its magnitude. P009's ResidualDeficitAcceptable reads 0161.
- Rationale: The two overlap and RC-2.2 gives no relation; P009 and P010 rely on residual deficit. Records: BCSO:0094; BCSO:0161.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: breaking (definitions change)

### C069 · P2 · BCSO:0208
- Current: BCSO_classes_v2.2.csv BCSO:0208 definition: "Degree of support for a translation claim under a declared evidence and validation framework."
- Proposed: Mapping confidence is support for a claim; TM level is the maturity class from TM_levels_v2.2.csv. P012 reads TM level; confidence does not substitute for it.
- Rationale: RC-2.2 does not relate the two and P012 names neither. Records: BCSO:0205; BCSO:0206; BCSO:0208.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C070 · P2 · BCSO:0146; BCSO:0279; BCSO:0106
- Current: BCSO_classes_v2.2.csv BCSO:0146 definition: "Relation in which one intervention, process, resource, or state changes the effect, safety, or feasibility of another."; BCSO_classes_v2.2.csv BCSO:0279 definition: "A dependency through which the state or dynamics of one component, subsystem, or scale influences another."; BCSO_classes_v2.2.csv BCSO:0106 definition: "Condition in which evidence items support incompatible or materially inconsistent propositions."
- Proposed: Rule: the relation (BCSOR:043, BCSOR:097, BCSOR:033) is the default; the class is used only when the tie needs attributes (gain, delay, grade), and one instance reifies exactly one relation edge.
- Rationale: Each tie can be stated two ways; RC-2.2 does not say which is authoritative. Records: BCSO:0106; BCSO:0146; BCSO:0279.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C071 · P3 · BCSO:0281; BCSO:0282
- Current: BCSO_classes_v2.2.csv BCSO:0281 definition: "Availability of multiple sufficiently substitutable components or pathways capable of supporting the same required function."; BCSO_classes_v2.2.csv BCSO:0282 definition: "Ability of structurally different components or pathways to perform overlapping functions under changing conditions."
- Proposed: Redundancy: structurally similar substitutes. Degeneracy: structurally different. Profiles declare the similarity test.
- Rationale: Separated only by "structurally different". Records: BCSO:0281; BCSO:0282.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C072 · P3 · BCSO:0119; BCSO:0137; BCSO:0187
- Current: BCSO_classes_v2.2.csv BCSO:0119 definition: "An observation-producing process selected to discriminate among relevant hypotheses or characterize severity/state."; BCSO_classes_v2.2.csv BCSO:0137 definition: "An action undertaken primarily to generate discriminating evidence, including controlled probes or tests."
- Proposed: Diagnostic intervention changes the system deliberately; Diagnostic test observes without doing so; Assessment adds interpretation.
- Rationale: The same act (peritoneal lavage) fits both. Records: BCSO:0119; BCSO:0137; BCSO:0187.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C073 · P3 · BCSO:0113; BCSO:0128; BCSO:0129
- Current: BCSO_classes_v2.2.csv BCSO:0113 definition: "A proposition about state, cause, mechanism, or future behavior that is subject to evaluation against evidence."
- Proposed: A forward-looking proposition with a stated outcome distribution and horizon is a Prognosis or Risk, not a bare Hypothesis.
- Rationale: Hypothesis includes "future behavior". Records: BCSO:0113.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C074 · P3 · BCSO:0131; BCSO:0275
- Current: BCSO_classes_v2.2.csv BCSO:0131 definition: "Expected or realized reduction in decision-relevant uncertainty produced by evidence or testing."; BCSO_classes_v2.2.csv BCSO:0275 definition: "Expected or realized improvement in decision quality attributable to obtaining additional information before action."
- Proposed: Information gain is an uncertainty reduction; Value of information is the decision-quality gain. Neither implies the other.
- Rationale: Easily confused across M08 and M17. Records: BCSO:0131; BCSO:0275.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C075 · P3 · BCSO:0216
- Current: BCSO_classes_v2.2.csv BCSO:0216 definition: "Similarity assertion used to compare systems without by itself entailing structural, functional, or causal equivalence."
- Proposed: Every analogy used in a decision is recorded as a heuristic translation mapping; informal analogy outside decisions need not be.
- Rationale: RC-2.2 does not say whether analogies must be mappings. Records: BCSO:0216.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C076 · P3 · BCSO:0229; BCSO:0127
- Current: BCSO_classes_v2.2.csv BCSO:0229 definition: "Defined interval or regime within a lifecycle, response, recovery, or progression."; BCSO_classes_v2.2.csv BCSO:0127 definition: "A categorized position within a modeled progression or lifecycle based on defined criteria."
- Proposed: Stage implies a progression model; Phase is any interval or regime of a response or lifecycle.
- Rationale: Overlap in clinical usage. Records: BCSO:0127; BCSO:0229.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C077 · P3 · BCSO:0266; BCSO:0271; BCSO:0267
- Current: BCSO_classes_v2.2.csv BCSO:0266 definition: "A declared state, function, performance criterion, safety property, or value to be pursued or preserved by a decision process."
- Proposed: A value held for choice is a Preference; an Objective is what the decision tries to achieve.
- Rationale: Objective lists "value". Records: BCSO:0266.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C078 · P3 · BCSO:0276; BCSO:0010
- Current: BCSO_classes_v2.2.csv BCSO:0276 definition: "A declared level of spatial, temporal, organizational, functional, or abstraction granularity at which a claim or model is evaluated."; BCSO_classes_v2.2.csv BCSO:0010 definition: "A declared level of organization used to distinguish nested system scales."
- Proposed: Hierarchy level is the organizational dimension of Scale.
- Rationale: Overlap on the organizational dimension. Records: BCSO:0276.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C079 · P3 · BCSO:0134; BCSO:0164
- Current: BCSO_classes_v2.2.csv BCSO:0134 definition: "An intervention intended primarily to reduce probability or impact of future dysfunction or recurrence."
- Proposed: Drop "recurrence" from 0134; recurrence is the subclass's job.
- Rationale: Parent and child differ only by whether prior recovery is required. Records: BCSO:0134.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: breaking (definitions change)

### C080 · P3 · BCSO:0153; BCSO:0154
- Current: BCSO_classes_v2.2.csv BCSO:0153 definition: "Criterion requiring termination, pause, or change of an intervention because of response, harm, futility, or boundary condition."; BCSO_classes_v2.2.csv BCSO:0154 definition: "Criterion requiring transfer to a higher- intensity action, authority, resource level, or diagnostic process."
- Proposed: Stopping rule ends or pauses the current intervention; Escalation criterion moves to a higher level.
- Rationale: Both include changing an intervention. Records: BCSO:0153.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C081 · P3 · BCSO:0167; BCSO:0232
- Current: BCSO_classes_v2.2.csv BCSO:0167 definition: "Time interval over which recovery or stability must be demonstrated."; BCSO_classes_v2.2.csv BCSO:0232 definition: "Time point or interval at which an outcome is evaluated."
- Proposed: Recovery horizon is an Outcome horizon for recovery criteria.
- Rationale: Siblings with overlapping meaning. Records: BCSO:0167; BCSO:0232.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C082 · P3 · BCSO:0081; BCSO:0082
- Current: BCSO_classes_v2.2.csv BCSO:0081 definition: "A process that produces, maintains, or propagates dysfunction or damage."; BCSO_classes_v2.2.csv BCSO:0082 definition: "A causal process or structure that generates a failure mode or dysfunctional state."
- Proposed: Pathological process is the occurrence; Failure mechanism is the explanatory structure.
- Rationale: Both are "a causal process". Records: BCSO:0081; BCSO:0082.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

### C083 · P3 · BCSO:0053; BCSO:0069
- Current: BCSO_classes_v2.2.csv BCSO:0053 definition: "Realized burden imposed by demand, disturbance, or internal process on a system component or function."; BCSO_classes_v2.2.csv BCSO:0069 definition: "Accumulated cost imposed by sustained or repeated adaptation or compensation."
- Proposed: Load is instantaneous; Adaptive burden is accumulated.
- Rationale: Load is defined as a burden. Records: BCSO:0053.
- Impact: Definitions of the listed classes; field 3 distinctions.
- Compatibility: clarifying

## New relations

About 30 relations were requested across records. Synonyms are merged into the 19 relations below (provisional IDs BCSOR:101 onward), plus inverse readings for 8 existing relations. Requests left out are listed under 'Considered, not proposed'.

```csv
id,label,family,domain_range,semantics
BCSOR:101,derived from / derivation of,Provenance,Information content entity -> Information content entity or observation act,"Relates an information artifact to the inputs it was computed, interpreted or operationalized from."
BCSOR:102,indicator of / indicated by,Epistemic,"Indicator, state variable, measurement record, or finding -> System state, state variable, or intervention target",Relates a measured or derived quantity to the state or target it stands in for.
BCSOR:103,is about / subject of,Epistemic,"Information content entity -> Entity, process, state, mechanism, variable, or agent","Relates an information artifact to what it describes, proposes or applies to."
BCSOR:104,assesses / assessed by,Response,"Outcome assessment or assessment process -> Outcome realization, state, or process",Relates an assessment to the realized outcome it evaluates (A46).
BCSOR:105,triggers / triggered by,Dynamics,"Event, state, response, or criterion -> Transition, process, intervention, or rule activation","Relates an initiating occurrence to the transition or action it starts, without asserting full causation."
BCSOR:106,satisfies (with BCSOR:107 violates),Constraint,"Entity, state, process, or record -> Requirement, criterion, safety invariant, or policy",Relates a subject to a requirement or criterion it meets. BCSOR:107 violates has the same domain and range.
BCSOR:107,violates,Constraint,"Entity, state, process, or record -> Requirement, criterion, safety invariant, or policy",Relates a subject to a requirement or criterion it fails.
BCSOR:108,has horizon,Temporal,"Information content entity, decision, or process -> Temporal specification","Relates a prediction, decision or scope to the time horizon over which it holds."
BCSOR:109,has phase / phase of,Temporal,"Process, response, trajectory, or progression -> Phase or stage",Relates a process to an ordered interval within it.
BCSOR:110,bears role / role of,Realizable,"Entity, process, or variable -> Role",Relates a bearer to a role it holds in a declared context.
BCSOR:111,inhibits / inhibited by,Causal,"Entity, process, or variable -> Process, function, capacity, or recovery","Relates a factor to a process or capacity it impedes or defeats, under a declared model."
BCSOR:112,tests / tested by,Epistemic,"Planned process, diagnostic test, or evidence item -> Hypothesis, assumption, mapping, or question",Relates a test or check to what it evaluates.
BCSOR:113,defined against / reference for,Resource,"Capacity, reserve, or demand -> Demand, function, or process","Relates a capacity or reserve to the demand it is measured against, and a demand to the function that imposes it (A06)."
BCSOR:114,realizes class / realized by,Translation,"Domain realization, process, or perturbation -> BCSO class, mechanism, or threat","Relates a target-domain item to the BCSO concept, mechanism or threat it instantiates."
BCSOR:115,gates / gated by,Governance,"Permission gate, validation obligation, precondition, or evidence sufficiency -> Action, intervention, mapping use, or state mutation",Relates a check to the action it must pass before execution.
BCSOR:116,conditions on,Causal,"Analysis, causal effect estimate, selection mechanism, or transportability assumption -> Causal variable","Relates an analysis or mechanism to a variable it adjusts for, stratifies on or selects on."
BCSOR:117,has quality / quality of,Realizable,"Entity, process, or information content entity -> Quality",Relates a bearer to a quality that inheres in it.
BCSOR:118,has member / member of,Mereological,"Collection, aggregate, or information content entity -> Entity, process, or information content entity",Non-mereological membership in a set or listing.
BCSOR:119,explained by,Translation,Counterexample -> Boundary condition,Relates a counterexample to the validity limit that accounts for it.
```

### C089 · P2 · BCSOR:101
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:101 derived from / derivation of | Provenance | Information content entity -> Information content entity or observation act | Relates an information artifact to the inputs it was computed, interpreted or operationalized from.
- Rationale: Merges requests for: derived from, computed from, result of, generated by, interprets, input to, combined with, operationalized as, propagated by. Records: BCSO:0096; BCSO:0097; BCSO:0098; BCSO:0104; BCSO:0109; BCSO:0121; BCSO:0123; BCSO:0181; BCSO:0272.
- Impact: Replaces follows/has provenance/maps to stand-ins in about 9 records.
- Compatibility: additive

### C090 · P1 · BCSOR:102 ; P018
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:102 indicator of / indicated by | Epistemic | Indicator, state variable, measurement record, or finding -> System state, state variable, or intervention target | Relates a measured or derived quantity to the state or target it stands in for.
- Rationale: Merges requests for: proxy for, indicator of, surrogate for. Records: BCSO:0099; BCSO:0139; BCSO:0254.
- Impact: P018 can check 'proxy improvement alone is insufficient' only if the proxy link exists.
- Compatibility: additive

### C091 · P2 · BCSOR:103
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:103 is about / subject of | Epistemic | Information content entity -> Entity, process, state, mechanism, variable, or agent | Relates an information artifact to what it describes, proposes or applies to.
- Rationale: Merges requests for: is about, represents, proposes, hypothesizes, applies to, has threat source, addresses hazard, uses mechanism. Records: BCSO:0082; BCSO:0113; BCSO:0114; BCSO:0116; BCSO:0117; BCSO:0130; BCSO:0140; BCSO:0163; BCSO:0267; BCSO:0272; BCSO:0290; BCSO:0300.
- Impact: Moves ties now held as attributes or prose into the graph.
- Compatibility: additive

### C092 · P2 · BCSOR:104
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:104 assesses / assessed by | Response | Outcome assessment or assessment process -> Outcome realization, state, or process | Relates an assessment to the realized outcome it evaluates (A46).
- Rationale: Merges requests for: assesses. Records: BCSO:0269; BCSO:0270.
- Impact: Benefit and Harm records link to realizations.
- Compatibility: additive

### C093 · P2 · BCSOR:105
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:105 triggers / triggered by | Dynamics | Event, state, response, or criterion -> Transition, process, intervention, or rule activation | Relates an initiating occurrence to the transition or action it starts, without asserting full causation.
- Rationale: Merges requests for: triggers, triggered by, initiates. Records: BCSO:0083; BCSO:0085; BCSO:0153; BCSO:0169.
- Impact: Stopping rules, precipitants and recurrences link directly.
- Compatibility: additive

### C094 · P2 · BCSOR:106 ; BCSOR:107
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:106 satisfies (with BCSOR:107 violates) | Constraint | Entity, state, process, or record -> Requirement, criterion, safety invariant, or policy | Relates a subject to a requirement or criterion it meets. BCSOR:107 violates has the same domain and range.
- Rationale: Merges requests for: satisfies, violates, fails to satisfy, meets criterion, meets end criterion, meets remission criterion. Records: BCSO:0079; BCSO:0158; BCSO:0180; BCSO:0197; BCSO:0221; BCSO:0297.
- Impact: Incident and Requirement records; replaces meets recovery criterion stand-ins.
- Compatibility: additive

### C095 · P2 · BCSOR:108
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:108 has horizon | Temporal | Information content entity, decision, or process -> Temporal specification | Relates a prediction, decision or scope to the time horizon over which it holds.
- Rationale: Merges requests for: has horizon, has validity horizon. Records: BCSO:0128; BCSO:0129; BCSO:0207; BCSO:0231.
- Impact: P005 H argument; replaces starts at / ends at and part of stand-ins.
- Compatibility: additive

### C096 · P3 · BCSOR:109
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:109 has phase / phase of | Temporal | Process, response, trajectory, or progression -> Phase or stage | Relates a process to an ordered interval within it.
- Rationale: Merges requests for: has phase, position in. Records: BCSO:0127; BCSO:0229.
- Impact: Replaces part of stand-ins.
- Compatibility: additive

### C097 · P2 · BCSOR:110
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:110 bears role / role of | Realizable | Entity, process, or variable -> Role | Relates a bearer to a role it holds in a declared context.
- Rationale: Merges requests for: bears role, acts as. Records: BCSO:0062; BCSO:0083; BCSO:0139; BCSO:0172; BCSO:0173; BCSO:0291.
- Impact: Needed by C030 and C031; replaces has function stand-ins.
- Compatibility: additive

### C098 · P2 · BCSOR:111
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:111 inhibits / inhibited by | Causal | Entity, process, or variable -> Process, function, capacity, or recovery | Relates a factor to a process or capacity it impedes or defeats, under a declared model.
- Rationale: Merges requests for: inhibits, impedes, defeats, defeated by. Records: BCSO:0086; BCSO:0092; BCSO:0281.
- Impact: Maintaining factor and common-cause links.
- Compatibility: additive

### C099 · P2 · BCSOR:112
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:112 tests / tested by | Epistemic | Planned process, diagnostic test, or evidence item -> Hypothesis, assumption, mapping, or question | Relates a test or check to what it evaluates.
- Rationale: Merges requests for: tests, tested by, evaluates, answered by. Records: BCSO:0118; BCSO:0263; BCSO:0265.
- Impact: Transport tests and assumption checks link directly.
- Compatibility: additive

### C100 · P2 · BCSOR:113
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:113 defined against / reference for | Resource | Capacity, reserve, or demand -> Demand, function, or process | Relates a capacity or reserve to the demand it is measured against, and a demand to the function that imposes it (A06).
- Rationale: Merges requests for: reserve relative to demand, bounded by reserve of, demand imposed by function. Records: BCSO:0049; BCSO:0050; BCSO:0052; BCSO:0067.
- Impact: P005 reserve contextuality; replaces moderated by stand-ins.
- Compatibility: additive

### C101 · P2 · BCSOR:114
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:114 realizes class / realized by | Translation | Domain realization, process, or perturbation -> BCSO class, mechanism, or threat | Relates a target-domain item to the BCSO concept, mechanism or threat it instantiates.
- Rationale: Merges requests for: instantiates, realizes class, realizes mechanism, instance of threat. Records: BCSO:0210; BCSO:0249; BCSO:0293.
- Impact: The core M13 link enters the graph.
- Compatibility: additive

### C102 · P2 · BCSOR:115
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:115 gates / gated by | Governance | Permission gate, validation obligation, precondition, or evidence sufficiency -> Action, intervention, mapping use, or state mutation | Relates a check to the action it must pass before execution.
- Rationale: Merges requests for: gates, unlocks, checks. Records: BCSO:0103; BCSO:0183; BCSO:0211.
- Impact: P007/P016 gate links.
- Compatibility: additive

### C103 · P2 · BCSOR:116
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:116 conditions on | Causal | Analysis, causal effect estimate, selection mechanism, or transportability assumption -> Causal variable | Relates an analysis or mechanism to a variable it adjusts for, stratifies on or selects on.
- Rationale: Merges requests for: adjusted for in, conditioned on in, selects on. Records: BCSO:0254; BCSO:0256; BCSO:0258; BCSO:0264.
- Impact: Collider and confounder checks become graph queries.
- Compatibility: additive

### C104 · P2 · BCSOR:117
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:117 has quality / quality of | Realizable | Entity, process, or information content entity -> Quality | Relates a bearer to a quality that inheres in it.
- Rationale: Merges requests for: has quality, dimension of, gain of test, value of test, bearer of noise/bias/freshness. Records: BCSO:0102; BCSO:0107; BCSO:0108; BCSO:0110; BCSO:0131; BCSO:0275.
- Impact: Quality records name their bearer by link.
- Compatibility: additive

### C105 · P3 · BCSOR:118
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:118 has member / member of | Mereological | Collection, aggregate, or information content entity -> Entity, process, or information content entity | Non-mereological membership in a set or listing.
- Rationale: Merges requests for: groups, enumerates, node of. Records: BCSO:0185; BCSO:0251; BCSO:0292.
- Impact: Replaces has part stand-ins for sets.
- Compatibility: additive

### C106 · P3 · BCSOR:119
- Current: (none: not in RC-2.2)
- Proposed: BCSOR:119 explained by | Translation | Counterexample -> Boundary condition | Relates a counterexample to the validity limit that accounts for it.
- Rationale: Merges requests for: explained by. Records: BCSO:0212; BCSO:0213.
- Impact: Two records.
- Compatibility: additive

### C107 · P2 · BCSOR:024; BCSOR:025; BCSOR:027; BCSOR:028; BCSOR:029; BCSOR:061; BCSOR:091; BCSOR:099
- Current: BCSOR_relations_v2.2.csv BCSOR:024 label: "causes"; BCSOR_relations_v2.2.csv BCSOR:025 label: "contributes to"; BCSOR_relations_v2.2.csv BCSOR:027 label: "moderated by"; BCSOR_relations_v2.2.csv BCSOR:028 label: "manifests as"; BCSOR_relations_v2.2.csv BCSOR:029 label: "evidence for"; BCSOR_relations_v2.2.csv BCSOR:061 label: "supports code"; BCSOR_relations_v2.2.csv BCSOR:091 label: "has preference"; BCSOR_relations_v2.2.csv BCSOR:099 label: "mitigated by"
- Proposed: Add inverse readings: caused by (024), contributed to by (025), modifies (027), manifestation of (028), supported by evidence (029), supported by (061), held by (091), protects (099).
- Rationale: Records must write these links on the other record or not at all. Merges requests for: secondary to, arises from, results from, manifestation of, cites evidence, supported by evidence, held by, protects, modifies. Records: BCSO:0093; BCSO:0095; BCSO:0140; BCSO:0170; BCSO:0198; BCSO:0257; BCSO:0271; BCSO:0295; BCSO:0300.
- Impact: Records can state the link from either end; graph builder must normalize direction.
- Compatibility: additive

## Relation domain and range

### C108 · P2 · BCSOR:055; BCSOR:056; BCSOR:057
- Current: BCSOR_relations_v2.2.csv BCSOR:055 domain_range: "Action, decision, or information -> Agent, role, policy, or authority"; BCSOR_relations_v2.2.csv BCSOR:056 domain_range: "Action, decision, or information -> Agent, role, policy, or authority"; BCSOR_relations_v2.2.csv BCSOR:057 domain_range: "Action, decision, or information -> Agent, role, policy, or authority"
- Proposed: Range: "Agent, role, policy, authority, or governance process" (adds Human review, Override, Escalation).
- Rationale: Records point reviewed by, overridden by and escalates to at processes; the semantics of 057 already says "capability process". Records: BCSO:0074; BCSO:0106; BCSO:0175; BCSO:0176; BCSO:0177; BCSO:0234.
- Impact: Existing out-of-range links become valid.
- Compatibility: additive (widens)

### C109 · P2 · BCSOR:064
- Current: BCSOR_relations_v2.2.csv BCSOR:064 domain_range: "Mapping, construct, or profile -> Construct, mapping metadata, or profile"
- Proposed: Restrict use to translation mappings and mapping metadata. Migrate other uses to derived from (BCSOR:101), is about (BCSOR:103) or the parent fixes C026 and C027.
- Rationale: maps to is used as a general stand-in across modules (parent proxies, utility to preference, tolerance to threshold, rule to output). Records: BCSO:0083; BCSO:0188; BCSO:0203; BCSO:0267; BCSO:0272; BCSO:0276; BCSO:0277; BCSO:0284.
- Impact: About 8 records must replace links.
- Compatibility: breaking (narrows)

### C110 · P2 · BCSOR:084
- Current: BCSOR_relations_v2.2.csv BCSOR:084 domain_range: "Causal variable -> Information content entity"
- Proposed: "Causal variable -> Role or causal model", asserted relative to a causal model.
- Rationale: The range Information content entity excludes the role classes themselves; records point at Causal model as a workaround. Records: BCSO:0251; BCSO:0257.
- Impact: Causal role links.
- Compatibility: additive (widens)

### C111 · P2 · BCSOR:075
- Current: BCSOR_relations_v2.2.csv BCSOR:075 domain_range: "Observation act -> Observation record or measurement record"
- Proposed: "Observation act, planned process, intervention, or process -> Observation record, measurement record, or other information content entity or outcome".
- Rationale: Tests, interventions, adjudication and data-generating processes have outputs; records use precedes or stretch has result. Records: BCSO:0112; BCSO:0137; BCSO:0202; BCSO:0203; BCSO:0265.
- Impact: Several records replace precedes stand-ins.
- Compatibility: additive (widens)

### C112 · P2 · BCSOR:001
- Current: BCSOR_relations_v2.2.csv BCSOR:001 domain_range: "Entity -> Entity"
- Proposed: "Entity or information content entity -> Entity or information content entity" (parts of plans, models, budgets, specifications).
- Rationale: Records use has part for plan steps, model assumptions, uncertainty budgets and scopes; the Entity domain does not fit. Records: BCSO:0143; BCSO:0207; BCSO:0209; BCSO:0245; BCSO:0255; BCSO:0261; BCSO:0263.
- Impact: Existing links become valid.
- Compatibility: additive (widens)

### C113 · P2 · BCSOR:100
- Current: BCSOR_relations_v2.2.csv BCSOR:100 domain_range: "System or high-consequence intervention -> Safety case"
- Proposed: Domain: "System, high-consequence intervention, or translation mapping".
- Rationale: TM4 mechanism-preserving mappings need a safety case but cannot link to one. Records: BCSO:0217.
- Impact: P012 entitlement for TM4 mappings.
- Compatibility: additive (widens)

### C114 · P2 · BCSOR:087
- Current: BCSOR_relations_v2.2.csv BCSOR:087 domain_range: "Causal claim or model -> Domain profile"
- Proposed: Domain: "Causal claim, model, or causal effect estimate".
- Rationale: Estimates are transported; the record uses the estimate as the claim. Records: BCSO:0262; BCSO:0264.
- Impact: Transport links.
- Compatibility: additive (widens)

### C115 · P3 · BCSOR:076
- Current: BCSOR_relations_v2.2.csv BCSOR:076 domain_range: "Observation act -> Measurement procedure"
- Proposed: Range: "Measurement procedure or plan specification".
- Rationale: A transport test protocol is not a measurement procedure. Records: BCSO:0265.
- Impact: One record.
- Compatibility: additive (widens)

### C116 · P3 · BCSOR:077; BCSOR:079
- Current: BCSOR_relations_v2.2.csv BCSOR:077 domain_range: "Measurement record or state variable -> Quantity kind"; BCSOR_relations_v2.2.csv BCSOR:079 domain_range: "Quantity value or state variable -> Unit of measure"
- Proposed: 077 domain adds Observable property; 079 domain adds Quantity kind and Measurement record.
- Rationale: Records link property to kind and kind or record to unit. Records: BCSO:0097; BCSO:0239; BCSO:0240.
- Impact: Existing links become valid.
- Compatibility: additive (widens)

### C117 · P3 · BCSOR:091; BCSOR:092
- Current: BCSOR_relations_v2.2.csv BCSOR:091 domain_range: "Agent, role, or policy -> Preference"; BCSOR_relations_v2.2.csv BCSOR:092 domain_range: "Agent, role, or policy -> Risk tolerance"
- Proposed: State that "policy" in the domain includes Decision policy (BCSO:0274).
- Rationale: Unclear whether decision policies may hold preferences and tolerances. Records: BCSO:0274.
- Impact: Clarifying.
- Compatibility: additive (widens)

### C118 · P3 · BCSOR:093
- Current: BCSOR_relations_v2.2.csv BCSOR:093 domain_range: "Decision process -> Decision rule"
- Proposed: Domain: "Decision process or functional entity" (controllers).
- Rationale: Controller uses a decision rule. Records: BCSO:0273.
- Impact: Existing link becomes valid.
- Compatibility: additive (widens)

### C119 · P3 · BCSOR:099
- Current: BCSOR_relations_v2.2.csv BCSOR:099 domain_range: "Hazard or threat -> Defense mechanism or intervention"
- Proposed: Domain: "Hazard, threat, or propagating process".
- Rationale: Cascades are mitigated but are processes, not hazards. Records: BCSO:0091.
- Impact: Existing link becomes valid.
- Compatibility: additive (widens)

### C120 · P3 · BCSOR:008
- Current: BCSOR_relations_v2.2.csv BCSOR:008 domain_range: "System entity or process -> Regulatory entity, target, or process"
- Proposed: Domain adds System state (a dysfunction has a declared reference).
- Rationale: Dysfunction uses has target for its reference. Records: BCSO:0078.
- Impact: Existing link becomes valid.
- Compatibility: additive (widens)

### C121 · P3 · BCSOR:032
- Current: BCSOR_relations_v2.2.csv BCSOR:032 domain_range: "Information content entity -> Proposition, evidence, or uncertainty"
- Proposed: Range adds confidence (Diagnostic confidence, Mapping confidence).
- Rationale: Records reach confidence classes through has uncertainty. Records: BCSO:0125; BCSO:0205; BCSO:0208.
- Impact: Existing links become valid.
- Compatibility: additive (widens)

### C122 · P3 · BCSOR:017
- Current: BCSOR_relations_v2.2.csv BCSOR:017 domain_range: "Process or system -> Resource or reserve"
- Proposed: Range adds Recovery debt (a recovery process repays it).
- Rationale: No link from recovery to the debt it repays; P010's clearest input. Records: BCSO:0157; BCSO:0160; BCSO:0171.
- Impact: New links on recovery records.
- Compatibility: additive (widens)

### C123 · P3 · BCSOR:095
- Current: BCSOR_relations_v2.2.csv BCSOR:095 domain_range: "Lower-scale variables or entities -> Aggregation rule"
- Proposed: Domain adds scale items (item-to-score aggregation). Uncertainty propagation moves to derived from.
- Rationale: Multiscale relation used for score items and for uncertainty. Records: BCSO:0104; BCSO:0243.
- Impact: Two records.
- Compatibility: additive (widens)

### C124 · P3 · BCSOR:001; BCSOR:002; BCSOR:004; BCSOR:044; BCSOR:069
- Current: BCSOR_relations_v2.2.csv BCSOR:001 domain_range: "Entity -> Entity"; BCSOR_relations_v2.2.csv BCSOR:002 domain_range: "Entity or process -> Entity or process"; BCSOR_relations_v2.2.csv BCSOR:004 domain_range: "Entity or function -> Function or process"; BCSOR_relations_v2.2.csv BCSOR:044 domain_range: "Entity, state, or process -> Temporal specification or entity"; BCSOR_relations_v2.2.csv BCSOR:069 domain_range: "Entity, state, or process -> Temporal specification or entity"
- Proposed: State a direction rule for paired labels: the first label reads subject to object; or give each direction a flag in the graph.
- Rationale: One ID covers both directions; the graph relies on the subject to tell direction. Records: BCSO:0002.
- Impact: Graph builder and checker.
- Compatibility: additive (rule only)

## Typos

### C084 · P3 · BCSO:0058
- Current: BCSO_classes_v2.2.csv BCSO:0058 definition: "A component, resource, interface, or process whose capacity constrains end-to- end system performance under current conditions."
- Proposed: Replace "end-to- end" with "end-to-end".
- Rationale: Spacing break in the frozen definition, quoted verbatim by the record. Records: BCSO:0058.
- Impact: Definition text only.
- Compatibility: clarifying

### C085 · P3 · BCSO:0124
- Current: BCSO_classes_v2.2.csv BCSO:0124 definition: "A justified classification or mechanism- level conclusion about a system condition at a specified time and context."
- Proposed: Replace "mechanism- level" with "mechanism-level".
- Rationale: Spacing break in the frozen definition, quoted verbatim by the record. Records: BCSO:0124.
- Impact: Definition text only.
- Compatibility: clarifying

### C086 · P3 · BCSO:0154
- Current: BCSO_classes_v2.2.csv BCSO:0154 definition: "Criterion requiring transfer to a higher- intensity action, authority, resource level, or diagnostic process."
- Proposed: Replace "higher- intensity" with "higher-intensity".
- Rationale: Spacing break in the frozen definition, quoted verbatim by the record. Records: BCSO:0154.
- Impact: Definition text only.
- Compatibility: clarifying

### C087 · P3 · BCSO:0184
- Current: BCSO_classes_v2.2.csv BCSO:0184 definition: "Record containing the decision, alternatives, evidence, uncertainty, rationale, authority, and outcome- monitoring obligation."
- Proposed: Replace "outcome- monitoring" with "outcome-monitoring".
- Rationale: Spacing break in the frozen definition, quoted verbatim by the record. Records: BCSO:0184.
- Impact: Definition text only.
- Compatibility: clarifying

### C088 · P3 · BCSO:0265
- Current: BCSO_classes_v2.2.csv BCSO:0265 definition: "An empirical or formal test designed to evaluate whether a causal or mechanistic claim transports across a declared source- target boundary."
- Proposed: Replace "source- target" with "source-target".
- Rationale: Spacing break in the frozen definition, quoted verbatim by the record. Records: BCSO:0265.
- Impact: Definition text only.
- Compatibility: clarifying

## Deferred: predicate coverage gaps
These have record evidence but are new predicates, which none of the change types covers. They are listed for the RC-2.3 owner to decide; no change ID is assigned.
- No predicate for Hazardous state (BCSO:0289) between Viable and Decompensated; records bind P001 and P016 as consumers.
- No Safe predicate, although P007 uses Safety(a, Z_t) as a conjunct (BCSO:0299). RC-2.2 also does not state that the safe set lies inside the viability envelope.
- No predicate evaluates a safety case as a whole, for example SafetyCaseValid (BCSO:0300).
- No predicate takes a causal effect estimate or a transport test result (BCSO:0262, BCSO:0265).
- No predicate for Deterioration (BCSO:0155), which the runtime needs as a trigger; none for Resilience (BCSO:0077).
- No predicate for a state supported but not corrected by external intervention (BCSO:0136).
- No predicate distinguishes a hypothetical (counterfactual) state argument from an actual one (BCSO:0259).

## Considered, not proposed
Reported in field 24 but left out: the record itself says an attribute or profile rule is enough, or the request is single-record and no target was proposed.
- Relations: becomes (0075; Transition plus follows suffices), bridges to (0136), has alternative (0184), occurs at location (0186), accepted by (0195), requests (0194), excludes (0200), supported by text span (0198, covered by inverse of 061), emerges from (0280), delivered through route (0283), return path differs (0286), regime endpoints (0285, 0287), rule holds in state (0278), has scope (0207), has TM level and has consequence class (0205, 0206; TM level is a value, not a class), contrasts / computed under / value of (0259, 0260, 0261), has time zero (0252), lies on path of (0255), has dimension (0240), invalidated by (0248), same condition as (0168), severity reduction (0164), has interference / agrees with (0244), delegation / acts on behalf of (0172, 0174).
- Classes: inter-assessor agreement (0234), missingness mechanism (0105), parameter identifiability (0111), patient-reported outcome (0138), definition version and crosswalk (0215), surrogate validity (0253), general time horizon (0207), apparent recovered state (0235; P010 covers it), event (0014; handled by the upper-level parent file).
- Definitions: System split (0001), Tolerance parent (0076), Boundary condition label collision (0213), use condition inside Acceleration of change (0225), Partial response graded usage (0151), pended authorizations (0201), Harm crossing an invariant (0270; A32 already gives safety priority), numbering and module placement (0024, 0233-0235).
- Typo-like spacing in 0205 ("domain- neutral") and in BCSOR:006, 038 and 083 ("time- indexed", "future- outcome", "measurement- producing"): no record reports them, so they are not proposed. Suspended hyphens in 0040, 0271 and 0274 are correct English.

## Compatibility
**Additive (safe).** New classes, new relations, inverse readings, widened domains and ranges, the upper-level parent file, and most source-basis additions. Existing records stay valid. Source-basis additions do make the checker require new predicate bindings in the named records, so `check_module.py` will fail until those records add field 18 roles; many records already bind them by role.

**Breaking.**
- Parent changes alter is_a closure and graph edges (0075, 0080, 0098, 0142, 0148, 0159, 0183, 0188, 0192, 0203, 0228, 0288, 0294, the 8 role classes, the 6 causal role classes, and the Failure mode subclasses).
- Predicate text changes alter outputs: P002 (deficit and support), P003 (no resolution by failure), P009 / BCSO:0235 alignment. The hemorrhage case test must be re-run against new expectations.
- Removing source-basis IDs (P002: 0092; P010: 0157) drops required bindings.
- Narrowed definitions (0129 Risk, 0168 Relapse, 0173 Role, 0181 Safety invariant, 0182 Audit trail, and the overlap rules that delete words from 0126, 0134, 0135) can move existing instances out of a class.
- Restricting BCSOR:064 maps to requires migrating about 8 records' links.

Suggested order: additive changes first (new classes and relations, so breaking changes have targets), then P1 predicate changes with the case test, then parent and definition changes with a full checker and graph rebuild.

## Regeneration
`python3 tools/collect_field24.py` rebuilds the field 24 review list. Run with `--grep <regex>` to see the records behind any item (for example `--grep P002`).

