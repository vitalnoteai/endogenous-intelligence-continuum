# Axioms

[Index](README.md) · [Proof](../DERIVATION.md)

The registry supplies the source. The equations are the declared finite interpretation. The number of valuations refers to independent Boolean circuit inputs, before expanding predicate dependencies. Each input must affect at least one row. For relations, the circuit is additional to the typed directed endpoints, evidence and context.

## A01 · Contextualized identity

Every system assertion SHALL identify or inherit a system context containing boundary, purpose, and relevant time horizon.

Mode · must

~~~text
A01 = ~(system_assertion) | (boundary & purpose & horizon)
~~~

9 true and 7 false of 16 Boolean valuations.

## A02 · State-time binding

A system state SHALL be indexed to time or an interval; a state assertion without temporal scope is incomplete.

Mode · must

~~~text
A02 = ~(state_assertion) | (instant | interval)
~~~

7 true and 1 false of 8 Boolean valuations.

## A03 · Observation-state separation

An observation SHALL NOT be treated as identical to the underlying state it is intended to measure.

Mode · must

~~~text
A03 = ~(observation) | (distinct_observation_and_state)
~~~

3 true and 1 false of 4 Boolean valuations.

## A04 · Targeted regulation

A regulated variable SHALL reference a target value, range, trajectory, or viability constraint.

Mode · must

~~~text
A04 = ~(regulated_variable) | (target_value | target_range | trajectory | viability_constraint)
~~~

31 true and 1 false of 32 Boolean valuations.

## A05 · Action is not success

Existence of control action SHALL NOT entail successful regulation.

Mode · must

~~~text
A05 = ~(control_action) | (~success_from_action_alone)
~~~

3 true and 1 false of 4 Boolean valuations.

## A06 · Reserve contextuality

Reserve SHALL be defined relative to function, demand class, accessibility, constraints, and time horizon.

Mode · must

~~~text
A06 = ~(reserve_claim) | (function & demand_class & accessibility & limits & horizon)
~~~

33 true and 31 false of 64 Boolean valuations.

## A07 · Compensation distinction

Compensation MAY preserve observed performance while underlying dysfunction persists; compensation SHALL NOT entail recovery.

Mode · must

~~~text
A07 = ~(compensation_claim) | (~recovery_from_compensation_alone)
~~~

3 true and 1 false of 4 Boolean valuations.

## A08 · Health beyond output

A claim of system health SHALL NOT be justified solely by current output when reserve, burden, stability, or control effort are materially relevant.

Mode · must

~~~text
A08 = ~(health_claim & other_factors_material) | (~current_output_only)
~~~

7 true and 1 false of 8 Boolean valuations.

## A09 · Many-to-many manifestation

A manifestation MAY arise from multiple mechanisms, and one mechanism MAY generate multiple manifestations.

Mode · may

~~~text
A09 = ~(manifestation_schema) | (multiple_causes_supported & multiple_manifestations_supported)
~~~

5 true and 3 false of 8 Boolean valuations.

## A10 · Mechanism/evidence distinction

A mechanism hypothesis SHALL be represented separately from the evidence used to support it.

Mode · must

~~~text
A10 = ~(mechanism_hypothesis) | (distinct_hypothesis_and_evidence)
~~~

3 true and 1 false of 4 Boolean valuations.

## A11 · Differential preservation

Competing hypotheses SHALL remain representable until excluded, rendered decision-irrelevant, or superseded by explicit reasoning.

Mode · must

~~~text
A11 = ~(competing_hypotheses) | (differential_retained | excluded_with_reason | irrelevant_with_reason | superseded_with_reason)
~~~

31 true and 1 false of 32 Boolean valuations.

## A12 · Uncertainty explicitness

Unknown, missing, conflicting, stale, and low- confidence SHALL NOT be silently collapsed into false or normal.

Mode · must

~~~text
A12 = ~(incomplete_evidence) | (uncertainty_kind_preserved & ~silent_default)
~~~

5 true and 3 false of 8 Boolean valuations.

## A13 · Provenance requirement

Evidence used for high-consequence inference SHALL carry sufficient provenance to reconstruct origin, method, time, and transformation.

Mode · must

~~~text
A13 = ~(consequential_inference) | (origin & method & evidence_time & transformations)
~~~

17 true and 15 false of 32 Boolean valuations.

## A14 · Causal-claim burden

A causal relation SHALL identify the causal model or assumptions under which the claim is intended to hold.

Mode · must

~~~text
A14 = ~(causal_assertion) | (causal_model | causal_assumptions)
~~~

7 true and 1 false of 8 Boolean valuations.

## A15 · Association non-equivalence

Temporal association or correlation SHALL NOT by itself entail causation.

Mode · must

~~~text
A15 = ~(causal_assertion) | (~association_alone)
~~~

3 true and 1 false of 4 Boolean valuations.

## A16 · Intervention rationale

A mechanism-targeted intervention SHALL reference a target, rationale, expected response, and monitoring criterion.

Mode · must

~~~text
A16 = ~(targeted_intervention) | (target & rationale & expected_response & monitoring_criterion)
~~~

17 true and 15 false of 32 Boolean valuations.

## A17 · Precondition enforcement

An intervention SHALL NOT be represented as executable when a mandatory precondition is unsatisfied.

Mode · must

~~~text
A17 = ~(executable_intervention) | (preconditions)
~~~

3 true and 1 false of 4 Boolean valuations.

## A18 · Contraindication precedence

An active hard contraindication SHALL block an intervention unless an explicitly authorized exception rule applies.

Mode · must

~~~text
A18 = ~(hard_contraindication) | (~intervention_permitted | authorized_exception)
~~~

7 true and 1 false of 8 Boolean valuations.

## A19 · Sequence semantics

A required intervention sequence SHALL be represented as dependencies or state conditions, not only as narrative order.

Mode · must

~~~text
A19 = ~(required_sequence) | (dependencies | state_conditions)
~~~

7 true and 1 false of 8 Boolean valuations.

## A20 · Nonresponse reassessment

Adequate intervention exposure followed by nonresponse SHALL create a reassessment obligation for mechanism, diagnosis, implementation, or boundary assumptions.

Mode · must

~~~text
A20 = ~(adequate_exposure & nonresponse) | (reassessment_obligation)
~~~

7 true and 1 false of 8 Boolean valuations.

## A21 · Adverse response monitoring

An intervention model SHALL permit monitoring for benefit and harm concurrently.

Mode · must

~~~text
A21 = ~(intervention_model) | (benefit_monitor & harm_monitor & simultaneous_monitoring)
~~~

9 true and 7 false of 16 Boolean valuations.

## A22 · Recovery persistence

Recovery SHALL reference explicit criteria and a persistence/recovery horizon appropriate to the target function.

Mode · must

~~~text
A22 = ~(recovery_claim) | (criteria & recovery_horizon)
~~~

5 true and 3 false of 8 Boolean valuations.

## A23 · Recovery burden test

Recovery SHALL NOT be inferred when target output is preserved only by unacceptable compensatory burden unless the domain profile explicitly defines that as the intended endpoint. Page 20 BCSO | Research Specification v1.0

Mode · must

~~~text
A23 = ~(recovery_claim & support_only & unacceptable_burden) | (supported_endpoint_declared)
~~~

15 true and 1 false of 16 Boolean valuations.

## A24 · Handoff sufficiency

A handoff SHOULD transfer relevant state, evidence, unresolved uncertainty, active actions, obligations, escalation criteria, and provenance required by the receiver.

Mode · should

~~~text
A24 = ~(handoff) | (state_transferred & evidence_transferred & uncertainty_transferred & actions_transferred & obligations_transferred & escalation_transferred & provenance_transferred)
~~~

129 true and 127 false of 256 Boolean valuations.

## A25 · Authority before mutation

Authoritative state mutation or high-consequence action SHALL be gated by the required role/authority and policy constraints.

Mode · must

~~~text
A25 = ~(authoritative_mutation | consequential_action) | (authority & policy_permits)
~~~

7 true and 9 false of 16 Boolean valuations.

## A26 · Audit reconstructability

The system SHALL permit reconstruction of material evidence, decisions, actions, overrides, actors, and times for governed decisions.

Mode · must

~~~text
A26 = ~(governed_decision) | (audit_evidence & audit_decisions & audit_actions & audit_overrides & audit_actors & audit_times)
~~~

65 true and 63 false of 128 Boolean valuations.

## A27 · External reuse

Where an established terminology or standard already defines a clinical concept adequately, BCSO SHOULD reference or align rather than duplicate it.

Mode · should

~~~text
A27 = ~(adequate_external_term) | (external_reference | explicit_alignment)
~~~

7 true and 1 false of 8 Boolean valuations.

## A28 · Typed mapping

Every cross-domain translation SHALL declare mapping type and scope; an analogy SHALL NOT be upgraded to causal equivalence without additional evidence.

Mode · must

~~~text
A28 = ~(cross_domain) | (mapping_kind & mapping_scope & (~analogy_promoted | causal_evidence))
~~~

19 true and 13 false of 32 Boolean valuations.

## A29 · Target-domain validation

A translated mechanism or intervention SHALL be independently validated in the target domain before high-consequence reliance.

Mode · must

~~~text
A29 = ~(translated & consequential_reliance) | (independent_target_validation)
~~~

7 true and 1 false of 8 Boolean valuations.

## A30 · Counterexample obligation

A proposed general principle SHALL specify observations or cases that would count against it.

Mode · must

~~~text
A30 = ~(general_principle) | (falsifier)
~~~

3 true and 1 false of 4 Boolean valuations.

## A31 · Boundary-condition obligation

Models and mappings SHALL specify known validity limits; absence of known limits does not imply universality.

Mode · must

~~~text
A31 = ~(model_or_mapping) | (limits_disclosed & ~universal_from_absence)
~~~

5 true and 3 false of 8 Boolean valuations.

## A32 · Safety priority

Safety invariants, legal constraints, authority, and explicit prohibitions SHALL dominate performance optimization.

Mode · must

~~~text
A32 = ~(optimization) | (safety_dominates & legal_constraints_dominate & authority_dominates & prohibitions_dominate)
~~~

17 true and 15 false of 32 Boolean valuations.

## A33 · No hidden semantic mutation

Automated reasoning MAY propose changes, but SHALL NOT silently change authoritative state when governance requires review/authorization.

Mode · must

~~~text
A33 = ~(automated_change & review_required) | (~authoritative_mutation | (change_disclosed & review_complete & authority))
~~~

57 true and 7 false of 64 Boolean valuations.

## A34 · Semantic determinacy

A computable BCSO profile SHALL define units, cardinality, value domains, and relation constraints sufficiently to support deterministic validation.

Mode · must

~~~text
A34 = ~(computable_profile) | (units_declared & cardinalities_declared & domains_declared & relation_constraints_declared)
~~~

17 true and 15 false of 32 Boolean valuations.

## A35 · Version provenance

Class, relation, mapping, and rule versions used in a decision SHALL be identifiable after later ontology revisions.

Mode · must

~~~text
A35 = ~(versioned_decision) | (class_version & relation_version & mapping_version & rule_version)
~~~

17 true and 15 false of 32 Boolean valuations.

## A36 · Reversibility awareness

Where an intervention is difficult or impossible to reverse, evidence and authority thresholds SHOULD reflect the increased consequence.

Mode · should

~~~text
A36 = ~(difficult_reversal) | (evidence_threshold_adjusted & authority_threshold_adjusted)
~~~

5 true and 3 false of 8 Boolean valuations.

## A37 · Multi-scale consistency

Claims at one organizational scale SHALL NOT be automatically projected to another scale without an explicit aggregation or decomposition model.

Mode · must

~~~text
A37 = ~(cross_scale_inference) | (aggregation_model | decomposition_model)
~~~

7 true and 1 false of 8 Boolean valuations.

## A38 · Goal plurality

When multiple objectives conflict, the domain profile SHALL declare priorities, trade-offs, or decision authority rather than assuming a single scalar objective.

Mode · must

~~~text
A38 = ~(objective_conflict) | (priorities | tradeoffs | decision_authority)
~~~

15 true and 1 false of 16 Boolean valuations.

## A39 · Model-error allowance

Domain models SHOULD include representation for model inadequacy or out-of-distribution conditions where materially relevant.

Mode · should

~~~text
A39 = ~(model_error_material) | (model_error_representable | distribution_shift_representable)
~~~

7 true and 1 false of 8 Boolean valuations.

## A40 · Falsifiability

Any claim of general cross-domain usefulness SHALL be accompanied by comparative tests capable of showing no benefit, harm, or failure of transfer.

Mode · must

~~~text
A40 = ~(cross_domain_usefulness) | (comparative_test & no_benefit_detectable & harm_detectable & failed_transfer_detectable)
~~~

17 true and 15 false of 32 Boolean valuations.

## A41 · Observation act/result separation

An observation act SHALL be represented separately from the observation record or result it produces; neither SHALL be treated as identical to the observed feature of interest.

Mode · must

~~~text
A41 = ~(observation_act) | (distinct_act_and_result & distinct_act_and_feature & distinct_result_and_feature)
~~~

9 true and 7 false of 16 Boolean valuations.

## A42 · Measurement determinacy

A quantitative measurement record SHALL identify or inherit quantity kind, value, unit or declared unitless status, procedure, time, and relevant context.

Mode · must

~~~text
A42 = ~(quantitative_record) | (quantity_kind & measured_value & (unit | unitless) & procedure & measurement_time & context)
~~~

131 true and 125 false of 256 Boolean valuations.

## A43 · Unit compatibility

Quantitative comparisons, thresholds, and arithmetic SHALL require compatible quantity kinds and units or an explicit validated conversion.

Mode · must

~~~text
A43 = ~(quantitative_operation) | ((compatible_kinds & compatible_units) | validated_conversion)
~~~

13 true and 3 false of 16 Boolean valuations.

## A44 · Procedure dependence

Measurement interpretation SHOULD preserve the measurement or observation procedure when procedure choice can materially change the result.

Mode · should

~~~text
A44 = ~(procedure_material) | (procedure_preserved)
~~~

3 true and 1 false of 4 Boolean valuations.

## A45 · Reference contextuality

Reference intervals, normal bands, and baselines SHALL identify the population, operating regime, method, or context to which they apply.

Mode · must

~~~text
A45 = ~(reference_interval) | (reference_population | operating_regime | reference_method | reference_context)
~~~

31 true and 1 false of 32 Boolean valuations.

## A46 · Outcome realization distinction

An outcome specification, an outcome realization, and an outcome assessment SHALL be distinct objects; satisfaction of one criterion SHALL NOT imply global recovery.

Mode · must

~~~text
A46 = ~(outcome_claim) | (distinct_spec_and_result & distinct_result_and_assessment & distinct_spec_and_assessment & ~recovery_from_one_criterion)
~~~

17 true and 15 false of 32 Boolean valuations.

## A47 · Recovery process/state distinction

A recovery process SHALL be distinguished from a recovered state and from an assertion that recovery criteria have been met.

Mode · must

~~~text
A47 = ~(recovery_process) | (distinct_process_and_state & distinct_process_and_claim)
~~~

5 true and 3 false of 8 Boolean valuations.

## A48 · Causal role contextuality

Confounder, mediator, collider, exposure, outcome, and effect-modifier roles SHALL be asserted relative to a declared causal question or model, not as timeless intrinsic types.

Mode · must

~~~text
A48 = ~(causal_role) | (causal_question | causal_model)
~~~

7 true and 1 false of 8 Boolean valuations.

## A49 · Estimand declaration

A causal effect estimate SHALL identify the estimand, target population or system, exposure contrast, outcome, horizon, estimator, and uncertainty representation.

Mode · must

~~~text
A49 = ~(causal_estimate) | (estimand & target_population_or_system & exposure_contrast & outcome & horizon & estimator & uncertainty_representation)
~~~

129 true and 127 false of 256 Boolean valuations.

## A50 · Transportability burden

Transport of causal or mechanistic evidence across populations or domains SHALL declare transport assumptions and SHALL NOT be inferred from structural similarity alone.

Mode · must

~~~text
A50 = ~(causal_transport) | (transport_assumptions & ~structural_similarity_alone)
~~~

5 true and 3 false of 8 Boolean valuations.

## A51 · Decision objective explicitness

A normative decision recommendation SHALL identify the objective, relevant benefits and harms, constraints, and decision authority or policy.

Mode · must

~~~text
A51 = ~(normative_recommendation) | (objective & benefits & harms & limits & (decision_authority | policy))
~~~

67 true and 61 false of 128 Boolean valuations.

## A52 · Value plurality

When stakeholder preferences or objectives conflict, a single utility or optimization score SHALL NOT be treated as value-neutral unless the aggregation rule and authority are explicit.

Mode · must

~~~text
A52 = ~(preference_conflict & scalar_value_neutral) | (aggregation_rule & authority)
~~~

13 true and 3 false of 16 Boolean valuations.

## A53 · Scale binding

A mechanistic, causal, reserve, or risk claim SHALL identify the scale at which it is intended to hold when cross-scale projection could change meaning.

Mode · must

~~~text
A53 = ~(scale_material & mechanism_reserve_risk_or_causal_claim) | (scale)
~~~

7 true and 1 false of 8 Boolean valuations.

## A54 · Aggregation transparency

Aggregation or decomposition across scales SHALL specify the rule and SHALL preserve known uncertainty, loss, or non-identifiability introduced by the transformation.

Mode · must

~~~text
A54 = ~(aggregation_or_decomposition) | (aggregation_rule & uncertainty_preserved & loss_preserved & nonidentifiability_preserved)
~~~

17 true and 15 false of 32 Boolean valuations.

## A55 · Network reserve semantics

Reserve represented in networked systems SHALL account for accessibility, topology, routing, dependency, and time-to-mobilization when these materially constrain use.

Mode · must

~~~text
A55 = ~(network_reserve & network_limits_material) | (accessibility & topology & routing & dependency & mobilization_time)
~~~

97 true and 31 false of 128 Boolean valuations.

## A56 · Regime awareness

Models of systems with tipping points, hysteresis, or regime shifts SHALL NOT assume reversible local dynamics across those boundaries without evidence.

Mode · must

~~~text
A56 = ~(cross_regime) | (~reversibility_assumed | reversibility_evidence)
~~~

7 true and 1 false of 8 Boolean valuations.

## A57 · Hazard primacy

A high-consequence deployment SHALL identify material hazards, safety invariants, containment or rollback mechanisms, and residual risk before optimization claims are accepted.

Mode · must

~~~text
A57 = ~(consequential_deployment) | (hazards & invariants & (containment | rollback) & residual_risk & before_optimization)
~~~

67 true and 61 false of 128 Boolean valuations.

## A58 · Adversarial distinction

Strategic or adversarial behavior SHALL be modeled separately from random disturbance when an actor can adapt in response to the system, policy, or detector.

Mode · must

~~~text
A58 = ~(adaptive_opponent) | (strategic_model & distinct_random_disturbance)
~~~

5 true and 3 false of 8 Boolean valuations.

## A59 · Maturity-gated use

The permitted consequence level of a translated mapping SHALL be bounded by its translation- maturity level, target-domain evidence, governance status, and known counterexamples.

Mode · must

~~~text
A59 = ~(translated_use) | (maturity_sufficient & target_evidence & governance & counterexamples_addressed)
~~~

17 true and 15 false of 32 Boolean valuations.

## A60 · Executable validation

A release claiming computability SHALL publish machine-testable constraints and competency tests sufficient to detect violations of its declared normative semantics.

Mode · must

~~~text
A60 = ~(computability_claim) | (machine_constraints & published_tests & violation_detection)
~~~

9 true and 7 false of 16 Boolean valuations.
