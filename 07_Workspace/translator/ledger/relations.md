# Relations

[Index](README.md) · [Proof](../DERIVATION.md)

The registry supplies the source. The equations are the declared finite interpretation. The number of valuations refers to independent Boolean circuit inputs, before expanding predicate dependencies. Each input must affect at least one row. For relations, the circuit is additional to the typed directed endpoints, evidence and context.

## BCSOR:001 · has part / part of

Relates a whole to a constituent or constituent to whole under a stated boundary. The first label of the pair holds from subject to object and the second from object to subject.

Entity or information content entity -> Entity or information content entity · 177 authored links

~~~text
BCSOR:001 = boundary & membership
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:002 · has process / process of

Relates a system to a process that occurs in or through it. The first label of the pair holds from subject to object and the second from object to subject.

Entity or process -> Entity or process · 48 authored links

~~~text
BCSOR:002 = process_occurs_in_system
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:003 · participates in

Relates an entity to a process in which it bears a role.

Entity or process -> Entity or process · 75 authored links

~~~text
BCSOR:003 = participant_role
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:004 · has function / function of

Relates an entity/system to a realizable function. The first label of the pair holds from subject to object and the second from object to subject.

Entity or function -> Function or process · 13 authored links

~~~text
BCSOR:004 = function_bearer
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:005 · realized in

Relates a function/disposition to the process that realizes it.

Entity or function -> Function or process · 35 authored links

~~~text
BCSOR:005 = realization_process
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:006 · has state

Relates a system/entity to its time- indexed state.

Entity or state -> System state or state variable · 4 authored links

~~~text
BCSOR:006 = state_time & state_owner
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:007 · has state variable

Relates a state/model to a variable used to characterize it.

Entity or state -> System state or state variable · 56 authored links

~~~text
BCSOR:007 = variable_characterizes_state
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:008 · has target

Relates regulated variable/process to target value, range, or trajectory.

System entity, state, or process -> Regulatory entity, target, or process · 20 authored links

~~~text
BCSOR:008 = target_value | target_range | trajectory
~~~

7 true and 1 false of 8 Boolean valuations.

## BCSOR:009 · regulated by

Relates a variable/function to its regulatory process/controller.

System entity or process -> Regulatory entity, target, or process · 11 authored links

~~~text
BCSOR:009 = regulation_link
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:010 · sensed by

Relates a variable/phenomenon to a sensor/observation process.

System entity or process -> Regulatory entity, target, or process · 16 authored links

~~~text
BCSOR:010 = sensor_channel
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:011 · estimated by

Relates latent state to an estimator/model.

System entity or process -> Regulatory entity, target, or process · 13 authored links

~~~text
BCSOR:011 = estimator_inputs
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:012 · controlled by

Relates process/variable to controller or policy.

System entity or process -> Regulatory entity, target, or process · 2 authored links

~~~text
BCSOR:012 = control_policy
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:013 · acts through

Relates control action to effector/interface.

System entity or process -> Regulatory entity, target, or process · 17 authored links

~~~text
BCSOR:013 = effector_interface
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:014 · feeds back to

Relates response information to a controller/decision process.

System entity or process -> Regulatory entity, target, or process · 14 authored links

~~~text
BCSOR:014 = feedback_channel & recipient
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:015 · consumes

Relates a process to resource consumed.

Process or system -> Resource or reserve · 32 authored links

~~~text
BCSOR:015 = consumption_account
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:016 · draws on reserve

Relates a process/compensation to reserve mobilized.

Process or system -> Resource or reserve · 6 authored links

~~~text
BCSOR:016 = reserve_draw & reserve_reference
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:017 · replenishes

Relates a process to resource/reserve restored.

Process or system -> Resource, reserve, or recovery debt · 9 authored links

~~~text
BCSOR:017 = replenishment_account
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:018 · constrained by

Relates entity/action/model to capacity, policy, boundary, or other constraint.

Entity, process, or model -> Constraint · 225 authored links

~~~text
BCSOR:018 = constraint_scope
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:019 · perturbed by

Relates system/state to perturbation.

System, state, or process -> Perturbation or response · 48 authored links

~~~text
BCSOR:019 = disturbance_input
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:020 · responds to

Relates system/process to perturbation/intervention.

System, state, or process -> Perturbation or response · 26 authored links

~~~text
BCSOR:020 = response_window
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:021 · compensates for

Relates compensatory process to deficit/dysfunction it masks or offsets.

Process or stressor -> Dysfunction, burden, or resource · 7 authored links

~~~text
BCSOR:021 = deficit_persists & offset_mechanism
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:022 · increases burden on

Relates stress/compensation to burdened resource/component.

Process or stressor -> Dysfunction, burden, or resource · 13 authored links

~~~text
BCSOR:022 = burden_channel & increase
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:023 · depletes

Relates process to resource or reserve reduction.

Process or system -> Resource or reserve · 13 authored links

~~~text
BCSOR:023 = depletion_account
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:024 · causes

Causal relation asserted only with explicit model, assumptions, and evidence scope.

Entity, process, or variable -> Entity, process, or variable · 70 authored links

~~~text
BCSOR:024 = (causal_model | causal_assumptions) & ~association_alone
~~~

3 true and 5 false of 8 Boolean valuations.

## BCSOR:025 · contributes to

Partial causal contribution that is neither necessary nor sufficient by itself.

Entity, process, or variable -> Entity, process, or variable · 309 authored links

~~~text
BCSOR:025 = contribution & (causal_model | causal_assumptions)
~~~

3 true and 5 false of 8 Boolean valuations.

## BCSOR:026 · mediated by

Relates causal influence to intermediate mechanism/process.

Entity, process, or variable -> Entity, process, or variable · 130 authored links

~~~text
BCSOR:026 = mediating_path & causal_question
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:027 · moderated by

Relates effect to context/variable that changes magnitude or direction.

Entity, process, or variable -> Entity, process, or variable · 175 authored links

~~~text
BCSOR:027 = modified_effect & causal_question
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:028 · manifests as

Relates underlying state/mechanism to observable manifestation.

State, mechanism, or condition -> Manifestation, severity, or prognosis · 50 authored links

~~~text
BCSOR:028 = manifestation_observed
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:029 · evidence for

Relates evidence item/set to proposition or hypothesis it supports.

Information content entity -> Proposition, evidence, or uncertainty · 20 authored links

~~~text
BCSOR:029 = support_for_proposition
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:030 · evidence against

Relates evidence item/set to proposition or hypothesis it weakens.

Information content entity -> Proposition, evidence, or uncertainty · 14 authored links

~~~text
BCSOR:030 = contrary_evidence
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:031 · has provenance

Relates information/assertion to provenance record.

Information content entity -> Provenance record · 64 authored links

~~~text
BCSOR:031 = origin & transformations
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:032 · has uncertainty

Relates estimate/assertion/decision to uncertainty representation.

Information content entity -> Proposition, evidence, uncertainty, or confidence · 102 authored links

~~~text
BCSOR:032 = uncertainty_representation
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:033 · conflicts with

Relates evidence/assertions that are materially inconsistent.

Information content entity -> Proposition, evidence, or uncertainty · 8 authored links

~~~text
BCSOR:033 = inconsistent_claims
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:034 · updates belief in

Relates new evidence to hypothesis belief revision.

Evidence or assessment -> Hypothesis, diagnosis, or belief state · 20 authored links

~~~text
BCSOR:034 = prior & posterior & evidence
~~~

1 true and 7 false of 8 Boolean valuations.

## BCSOR:035 · discriminates among

Relates test/evidence to competing hypotheses.

Evidence or assessment -> Hypothesis, diagnosis, or belief state · 12 authored links

~~~text
BCSOR:035 = differing_predictions
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:036 · diagnoses

Relates assessment/decision process to diagnosed condition/mechanism.

Evidence or assessment -> Hypothesis, diagnosis, or belief state · 7 authored links

~~~text
BCSOR:036 = diagnostic_assessment
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:037 · has severity

Relates condition/dysfunction to severity measure.

State, mechanism, or condition -> Manifestation, severity, or prognosis · 24 authored links

~~~text
BCSOR:037 = severity_scale
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:038 · has prognosis

Relates state/condition to future- outcome prediction.

State, mechanism, or condition -> Manifestation, severity, or prognosis · 10 authored links

~~~text
BCSOR:038 = prognostic_horizon
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:039 · targets

Relates intervention to target variable, mechanism, component, or behavior.

Intervention or decision -> Target, rationale, condition, or interaction · 52 authored links

~~~text
BCSOR:039 = target_specified
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:040 · justified by

Relates intervention/decision to rationale and supporting evidence.

Intervention or decision -> Target, rationale, condition, or interaction · 27 authored links

~~~text
BCSOR:040 = rationale
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:041 · requires precondition

Relates action to state/condition that must hold before action.

Intervention or decision -> Target, rationale, condition, or interaction · 29 authored links

~~~text
BCSOR:041 = required_condition
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:042 · contraindicated by

Relates action to condition that blocks or raises action threshold.

Intervention or decision -> Target, rationale, condition, or interaction · 4 authored links

~~~text
BCSOR:042 = contraindication_scope
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:043 · interacts with

Relates interventions/processes whose effects are mutually modified.

Intervention or decision -> Target, rationale, condition, or interaction · 16 authored links

~~~text
BCSOR:043 = interaction_context
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:044 · precedes / follows

Ordered temporal/sequence relation. The first label of the pair holds from subject to object and the second from object to subject.

Entity, state, or process -> Temporal specification or entity · 119 authored links

~~~text
BCSOR:044 = before
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:045 · requires prior completion of

Dependency requiring another action/process to reach a completion criterion.

Process or intervention -> Process or intervention · 4 authored links

~~~text
BCSOR:045 = prerequisite_completion
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:046 · expected to produce

Relates intervention to expected response.

Intervention or response -> Response or outcome · 12 authored links

~~~text
BCSOR:046 = forecast & expected_window
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:047 · produced observed response

Relates an intervention to a temporally associated observed response; causal attribution requires separate causal evidence or a declared causal model.

Intervention or response -> Response or outcome · 0 authored links

~~~text
BCSOR:047 = observed_response & temporal_association & ~causality_from_timing_alone
~~~

1 true and 7 false of 8 Boolean valuations.

## BCSOR:048 · has adverse effect

Relates intervention to adverse outcome when causal/plausible relation is asserted.

Intervention or response -> Response or outcome · 8 authored links

~~~text
BCSOR:048 = observed_harm
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:049 · meets response criterion

Relates observed response to declared response criterion.

Intervention or response -> Response or outcome · 2 authored links

~~~text
BCSOR:049 = response_test_passed
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:050 · meets recovery criterion

Relates state/trajectory to declared recovery criterion.

State, event, or intervention -> Recovery criterion, recurrence, or risk · 4 authored links

~~~text
BCSOR:050 = recovery_test_passed & recovery_horizon
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:051 · recurs after

Relates recurrence event to prior recovery/remission period.

State, event, or intervention -> Recovery criterion, recurrence, or risk · 4 authored links

~~~text
BCSOR:051 = reappeared & (prior_recovery | prior_remission)
~~~

3 true and 5 false of 8 Boolean valuations.

## BCSOR:052 · reduces recurrence risk

Relates preventive intervention to recurrence-risk change, requiring evidence scope.

State, event, or intervention -> Recovery criterion, recurrence, or risk · 2 authored links

~~~text
BCSOR:052 = risk_reduced & evidence_scope
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:053 · authorized by

Relates action/decision to role/authority.

Action, decision, or information -> Agent, role, policy, or authority · 33 authored links

~~~text
BCSOR:053 = authority & role
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:054 · performed by

Relates action/process to agent.

Action, decision, or information -> Agent, role, policy, or authority · 20 authored links

~~~text
BCSOR:054 = actor
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:055 · reviewed by

Relates assertion/action/decision to reviewer.

Action, decision, or information -> Agent, role, policy, authority, or governance process · 10 authored links

~~~text
BCSOR:055 = reviewer
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:056 · overridden by

Relates recommendation/default to authorized override.

Action, decision, or information -> Agent, role, policy, authority, or governance process · 3 authored links

~~~text
BCSOR:056 = authorized_exception & override_trace
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:057 · escalates to

Relates issue/state to higher authority/capability process.

Action, decision, or information -> Agent, role, policy, authority, or governance process · 16 authored links

~~~text
BCSOR:057 = escalation_recorded
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:058 · handed off to

Relates responsibility/state packet to receiving agent/system.

Action, decision, or information -> Agent, role, policy, or authority · 5 authored links

~~~text
BCSOR:058 = recipient & handoff
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:059 · governed by

Relates action/system to policy/requirement.

Action, decision, or information -> Agent, role, policy, or authority · 60 authored links

~~~text
BCSOR:059 = policy
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:060 · recorded in

Relates event/assertion to documentation/audit record.

Entity, event, or assertion -> Documentation or audit record · 63 authored links

~~~text
BCSOR:060 = documented_event
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:061 · supports code

Relates source clinical evidence to coding assertion.

Clinical evidence or administrative artifact -> Administrative artifact or rule · 2 authored links

~~~text
BCSOR:061 = coding_evidence
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:062 · supports claim

Relates documentation/coding/evidence to claim.

Clinical evidence or administrative artifact -> Administrative artifact or rule · 4 authored links

~~~text
BCSOR:062 = claim_evidence
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:063 · evaluated under

Relates claim/action to coverage/policy rules.

Clinical evidence or administrative artifact -> Administrative artifact or rule · 6 authored links

~~~text
BCSOR:063 = adjudication_rule
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:064 · maps to

Relates source construct to target construct with mapping type.

Mapping, construct, or profile -> Construct, mapping metadata, or profile · 103 authored links

~~~text
BCSOR:064 = mapping_kind & mapping_scope
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:065 · has mapping type

Relates translation mapping to its semantic strength/type.

Mapping, construct, or profile -> Construct, mapping metadata, or profile · 4 authored links

~~~text
BCSOR:065 = mapping_kind
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:066 · has boundary condition

Relates model/mapping/claim to validity condition.

Mapping, construct, or profile -> Construct, mapping metadata, or profile · 135 authored links

~~~text
BCSOR:066 = boundary_condition
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:067 · has counterexample

Relates generalization/mapping to evidence demonstrating failure.

Mapping, construct, or profile -> Construct, mapping metadata, or profile · 13 authored links

~~~text
BCSOR:067 = falsifier & counterexample
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:068 · valid in domain profile

Relates class/rule/mapping to target profile in which it has been validated.

Mapping, construct, or profile -> Construct, mapping metadata, or profile · 19 authored links

~~~text
BCSOR:068 = domain_profile & target_evidence
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:069 · starts at / ends at

Relates state/process to temporal boundary.

Entity, state, or process -> Temporal specification or entity · 30 authored links

~~~text
BCSOR:069 = (start & ~end) | (end & ~start)
~~~

2 true and 2 false of 4 Boolean valuations.

## BCSOR:070 · persists for

Relates state/response to duration/persistence specification.

Entity, state, or process -> Temporal specification or entity · 23 authored links

~~~text
BCSOR:070 = duration
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:071 · has latency

Relates cause/intervention to delay before defined response.

Entity, state, or process -> Temporal specification or entity · 34 authored links

~~~text
BCSOR:071 = delay
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:072 · has trend

Relates variable/measure series to temporal pattern.

Entity, state, or process -> Temporal specification or entity · 12 authored links

~~~text
BCSOR:072 = trend & interval
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:073 · changes at rate

Relates variable to rate-of-change measure.

Entity, state, or process -> Temporal specification or entity · 14 authored links

~~~text
BCSOR:073 = rate & time_unit
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:074 · observes

Links an observation act to the feature or property it observes.

Observation act -> Feature of interest or observable property · 17 authored links

~~~text
BCSOR:074 = feature_of_interest & distinct_act_and_feature
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:075 · has result

Links an observation or measurement act to its resulting information artifact.

Observation act, planned process, intervention, or process -> Observation record, measurement record, or other information content entity or outcome · 20 authored links

~~~text
BCSOR:075 = distinct_act_and_result
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:076 · uses procedure

Links an observation act to its declared procedure.

Observation act -> Measurement procedure or plan specification · 6 authored links

~~~text
BCSOR:076 = procedure
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:077 · has quantity kind

Declares the dimensional or semantic quantity kind of a measurable variable or result.

Measurement record, state variable, or observable property -> Quantity kind · 29 authored links

~~~text
BCSOR:077 = quantity_kind
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:078 · has quantity value

Links a measurement record to a value representation.

Measurement record -> Quantity value · 1 authored links

~~~text
BCSOR:078 = measured_value
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:079 · has unit

Associates a value or variable with a unit.

Quantity value, state variable, quantity kind, or measurement record -> Unit of measure · 46 authored links

~~~text
BCSOR:079 = unit
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:080 · has scale

Associates a value or variable with an interpretation scale.

Measurement record or variable -> Measurement scale · 26 authored links

~~~text
BCSOR:080 = measurement_scale
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:081 · has measurement uncertainty

Associates a measurement result with procedure-linked uncertainty.

Measurement record -> Measurement uncertainty · 3 authored links

~~~text
BCSOR:081 = uncertainty_representation & procedure
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:082 · has reference interval

Links a measurement interpretation to its declared reference region.

Measurement record or observable property -> Reference interval · 12 authored links

~~~text
BCSOR:082 = reference_context
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:083 · has calibration state

Declares calibration validity associated with a measurement- producing entity or procedure.

Sensor or measurement procedure -> Calibration state · 2 authored links

~~~text
BCSOR:083 = calibration_state
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:084 · has causal role

Declares a variable role such as exposure, outcome, confounder, mediator, collider, or effect modifier in a causal model.

Causal variable -> Causal role, causal variable, or causal model · 8 authored links

~~~text
BCSOR:084 = causal_question | causal_model
~~~

3 true and 1 false of 4 Boolean valuations.

## BCSOR:085 · has estimand

Links an estimate to the causal effect it estimates.

Causal effect estimate -> Causal effect · 3 authored links

~~~text
BCSOR:085 = estimand
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:086 · depends on assumption

Links a causal result to an assumption required for identification or transport.

Causal claim or effect estimate -> Identification assumption or transportability assumption · 16 authored links

~~~text
BCSOR:086 = causal_assumptions | transport_assumptions
~~~

3 true and 1 false of 4 Boolean valuations.

## BCSOR:087 · transported to

Declares the target profile to which a causal or mechanistic claim is proposed to transport.

Causal claim, model, or causal effect estimate -> Domain profile · 3 authored links

~~~text
BCSOR:087 = target_population_or_system & transport_assumptions
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:088 · has objective

Links a decision system or policy to a declared objective.

Decision process, policy, or system -> Objective · 17 authored links

~~~text
BCSOR:088 = objective
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:089 · has utility

Links an option or outcome to a declared utility representation.

Outcome or decision option -> Utility · 3 authored links

~~~text
BCSOR:089 = utility_function
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:090 · has loss

Links an option or outcome to a declared loss representation.

Outcome or decision option -> Loss · 4 authored links

~~~text
BCSOR:090 = loss_function
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:091 · has preference

Links stakeholder or policy authority to an explicit preference ordering.

Agent, role, or policy, including decision policy -> Preference · 4 authored links

~~~text
BCSOR:091 = preference_order & stakeholder
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:092 · has risk tolerance

Links a decision authority to a declared risk tolerance.

Agent, role, or policy, including decision policy -> Risk tolerance · 6 authored links

~~~text
BCSOR:092 = risk_tolerance & decision_authority
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:093 · uses decision rule

Links a decision process to its rule.

Decision process or functional entity -> Decision rule · 18 authored links

~~~text
BCSOR:093 = decision_rule
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:094 · valid at scale

Declares the scale at which an assertion is intended to hold.

Assertion, model, or mapping -> Scale · 44 authored links

~~~text
BCSOR:094 = scale
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:095 · aggregated by

Links lower-scale elements to a rule used for higher-scale representation.

Lower-scale variables, entities, or scale items -> Aggregation rule · 20 authored links

~~~text
BCSOR:095 = aggregation_rule & uncertainty_preserved
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:096 · decomposed by

Links a higher-scale construct to a decomposition rule.

Higher-scale construct -> Decomposition rule · 3 authored links

~~~text
BCSOR:096 = decomposition_model
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:097 · coupled to

Declares a dependency that affects dynamics across components or scales.

Subsystem, component, or scale -> Subsystem, component, or scale · 36 authored links

~~~text
BCSOR:097 = coupling_law
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:098 · has hazard

Links a system or action to a recognized hazard.

System, intervention, or process -> Hazard · 48 authored links

~~~text
BCSOR:098 = hazard
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:099 · mitigated by

Links a hazard or threat to a mitigating mechanism or action.

Hazard, threat, or propagating process -> Defense mechanism or intervention · 15 authored links

~~~text
BCSOR:099 = mitigation
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:100 · supported by safety case

Links a governed deployment or action to its evidence-backed safety argument.

System, high-consequence intervention, or translation mapping -> Safety case · 2 authored links

~~~text
BCSOR:100 = safety_case
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:101 · derived from / derivation of

Relates an information artifact to the inputs it was computed, interpreted or operationalized from.

Information content entity -> Information content entity or observation act · 145 authored links

~~~text
BCSOR:101 = source_record & transformations
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:102 · indicator of / indicated by

Relates a measured or derived quantity to the state or target it stands in for.

Indicator, state variable, measurement record, or finding -> System state, state variable, or intervention target · 77 authored links

~~~text
BCSOR:102 = indicator_evidence
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:103 · is about / subject of

Relates an information artifact to what it describes, proposes or applies to.

Information content entity -> Entity, process, state, mechanism, variable, or agent · 174 authored links

~~~text
BCSOR:103 = subject
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:104 · assesses / assessed by

Relates an assessment to the realized outcome it evaluates (A46).

Outcome assessment or assessment process -> Outcome realization, state, or process · 17 authored links

~~~text
BCSOR:104 = assessment & distinct_result_and_assessment
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:105 · triggers / triggered by

Relates an initiating occurrence to the transition or action it starts, without asserting full causation.

Event, state, response, or criterion -> Transition, process, intervention, or rule activation · 73 authored links

~~~text
BCSOR:105 = trigger_condition
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:106 · satisfies

Relates a subject to a requirement or criterion it meets.

Entity, state, process, or record -> Requirement, criterion, safety invariant, or policy · 9 authored links

~~~text
BCSOR:106 = criterion_met
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:107 · violates

Relates a subject to a requirement or criterion it fails to meet.

Entity, state, process, or record -> Requirement, criterion, safety invariant, or policy · 9 authored links

~~~text
BCSOR:107 = criterion_violated
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:108 · has horizon

Relates a prediction, decision or scope to the time horizon over which it holds.

Information content entity, decision, or process -> Temporal specification · 16 authored links

~~~text
BCSOR:108 = horizon
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:109 · has phase / phase of

Relates a process to an ordered interval within it.

Process, response, trajectory, or progression -> Phase or stage · 15 authored links

~~~text
BCSOR:109 = phase
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:110 · bears role / role of

Relates a bearer to a role it holds in a declared context.

Entity, process, or variable -> Role · 24 authored links

~~~text
BCSOR:110 = role
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:111 · inhibits / inhibited by

Relates a factor to a process or capacity it impedes or defeats, under a declared model.

Entity, process, or variable -> Process, function, capacity, or recovery · 135 authored links

~~~text
BCSOR:111 = inhibitory_effect
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:112 · tests / tested by

Relates a test or check to what it evaluates.

Planned process, diagnostic test, or evidence item -> Hypothesis, assumption, mapping, or question · 39 authored links

~~~text
BCSOR:112 = testable_prediction
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:113 · defined against / reference for

Relates a capacity or reserve to the demand it is measured against, and a demand to the function that imposes it (A06).

Capacity, reserve, or demand -> Demand, function, or process · 14 authored links

~~~text
BCSOR:113 = reference_demand
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:114 · realizes class / realized by

Relates a target-domain item to the BCSO concept, mechanism or threat it instantiates.

Domain realization, process, or perturbation -> BCSO class, mechanism, or threat · 7 authored links

~~~text
BCSOR:114 = realization_mapping
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:115 · gates / gated by

Relates a check to the action it must pass before execution.

Permission gate, validation obligation, precondition, or evidence sufficiency -> Action, intervention, mapping use, or state mutation · 22 authored links

~~~text
BCSOR:115 = gate_condition
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:116 · conditions on

Relates an analysis or mechanism to a variable it adjusts for, stratifies on or selects on.

Analysis, causal effect estimate, selection mechanism, or transportability assumption -> Causal variable · 3 authored links

~~~text
BCSOR:116 = conditioning_variable
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:117 · has quality / quality of

Relates a bearer to a quality that inheres in it.

Entity, process, or information content entity -> Quality · 140 authored links

~~~text
BCSOR:117 = quality
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:118 · has member / member of

Non-mereological membership in a set or listing.

Collection, aggregate, or information content entity -> Entity, process, or information content entity · 85 authored links

~~~text
BCSOR:118 = membership
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:119 · explained by

Relates a counterexample to the validity limit that accounts for it.

Counterexample -> Boundary condition · 0 authored links

~~~text
BCSOR:119 = counterexample & explanatory_limit
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:120 · binds / bound by

Relates an agent to the target or site it associates with; binding alone asserts no functional consequence.

Ligand, messenger, or agent -> Target, receptor, or binding site · 32 authored links

~~~text
BCSOR:120 = binding_target
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:121 · modulates / modulated by

Relates a modulator to the function whose gain, sensitivity, threshold or set point it changes without supplying the function.

Modulator, agent, or modulatory signal -> Function, process, target, or parameter · 86 authored links

~~~text
BCSOR:121 = modulation & target
~~~

1 true and 3 false of 4 Boolean valuations.

## BCSOR:122 · acts at / site of action of

Relates an agent to the target interaction through which its effect is initiated (mechanism of action).

Agent, ligand, or modulator -> Pharmacological target, receptor, or binding site · 24 authored links

~~~text
BCSOR:122 = site_of_action
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:123 · administered by route / route of

Relates a delivery of an agent to the route by which it enters the system.

Administration event or administered agent -> Administration route · 3 authored links

~~~text
BCSOR:123 = route
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:124 · transformed into / formed from

Relates a parent agent to the product a biotransformation or processing step forms from it.

Administered agent, metabolite, or messenger -> Transformation product or active metabolite · 6 authored links

~~~text
BCSOR:124 = transformation_product
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:125 · has exposure / exposure of

Relates a system or site to the exposure it receives from an agent over a declared interval.

System, compartment, or target -> Exposure or exposure metric · 9 authored links

~~~text
BCSOR:125 = exposure
~~~

1 true and 1 false of 2 Boolean valuations.

## BCSOR:126 · counteracts / counteracted by

Relates a mechanism of action or intervention to the maintained causal mechanism (or mechanism hypothesis) whose effect it is chosen to oppose; asserts the mechanistic rationale, not an achieved effect (P018).

Mechanism of action, intervention, or agent -> Mechanism, mechanism hypothesis, or pathological process · 38 authored links

~~~text
BCSOR:126 = opposing_mechanism & target
~~~

1 true and 3 false of 4 Boolean valuations.
