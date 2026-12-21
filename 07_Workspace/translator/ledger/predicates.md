# Predicates

[Index](README.md) · [Proof](../DERIVATION.md)

The registry supplies the source. The equations are the declared finite interpretation. The number of valuations refers to independent Boolean circuit inputs, before expanding predicate dependencies. Each input must affect at least one row. For relations, the circuit is additional to the typed directed endpoints, evidence and context.

## P001 · Viable

WithinViabilityEnvelope(X_t,Profile) AND HardInvariantsSatisfied(Z_t) AND CriticalResourcesAboveFloor(Z_t,Profile) AND NOT UncontainedCriticalFailure(Z_t).

Basis · BCSO:0020; BCSO:0181; BCSO:0209

~~~text
P001 = within_envelope & invariants & critical_resources & ~uncontained_failure
~~~

1 true and 15 false of 16 Boolean valuations.

## P002 · Compensated

FunctionWithinTarget(Z_t,Profile) AND DeficitPersists(Z_t) AND CompensationActive(Z_t). DeficitPersists(Z_t): a declared Dysfunction (BCSO:0078) or Resource deficit (BCSO:0057) that the compensation offsets is still present; the profile states which. CompensationActive(Z_t): internal compensation (BCSO:0065) is active; external support (BCSO:0136) does not count as compensation unless the profile says so.

Basis · BCSO:0065; BCSO:0066; BCSO:0209

~~~text
P002 = function_within_target & deficit_persists & (internal_compensation | (external_support & counts_external))
~~~

5 true and 27 false of 32 Boolean valuations.

## P003 · StrainedCompensation

Compensated(Z_t,Profile) AND ControlEffortAboveBaseline(Z_t) AND (ReserveBelowFloor(Z_t) OR BurdenAboveCeiling(Z_t) OR AdverseSustainabilityTrend(Z_t)). ControlEffortAboveBaseline is assessed on profile-named channels, not a single proxy. A fall in an effort proxy at a step where Decompensated(Z_t-1, Z_t, Profile) is TRUE SHALL NOT be read as strain resolving.

Basis · BCSO:0050; BCSO:0069; BCSO:0072; BCSO:0073; BCSO:0042; BCSO:0223; BCSO:0209

~~~text
P003 = P002 & named_effort_above_baseline & (reserve_below_floor | burden_above_ceiling | adverse_trend)
~~~

7 true and 25 false of 32 Boolean valuations.

## P004 · Decompensated

A transition from viable/compensated operation to loss of viability or required function where compensation is insufficient, saturated, exhausted, or failed.

Basis · BCSO:0074; BCSO:0209

~~~text
P004 = (previous_viable | previous_compensated) & (~P001 | required_function_lost) & (insufficient | saturated | exhausted | compensation_failed)
~~~

135 true and 121 false of 256 Boolean valuations.

## P005 · ReserveAdequate

The profile-defined accessible reserve function meets required magnitude, topology/accessibility, mobilization-time, replenishment, and horizon constraints. No universal scalar reserve equation is implied.

Basis · BCSO:0050; BCSO:0051; BCSO:0068; BCSO:0283; BCSO:0231; BCSO:0209

~~~text
P005 = reserve_magnitude & accessibility & topology & mobilization_time & replenishment & reserve_horizon
~~~

1 true and 63 false of 64 Boolean valuations.

## P006 · EvidenceSufficient

Required evidence exists and satisfies profile-defined freshness, scope, provenance, integrity, independence/dependence, and uncertainty policy for the proposed use.

Basis · BCSO:0101; BCSO:0103; BCSO:0109; BCSO:0110; BCSO:0209

~~~text
P006 = evidence_exists & fresh & evidence_scope & provenance & integrity & dependence_policy & uncertainty_policy
~~~

1 true and 127 false of 128 Boolean valuations.

## P007 · ActionAdmissible

Safety(a,Z_t) AND Authority(a,G_t) AND Preconditions(a,Z_t) AND Resources(a,Z_t) AND NOT HardContraindication(a,Z_t). UNKNOWN does not authorize consequence-bearing action unless an explicit safe exception exists.

Basis · BCSO:0133; BCSO:0174; BCSO:0181; BCSO:0144; BCSO:0145; BCSO:0183

~~~text
P007 = safety & authority & preconditions & resources & ~hard_contraindication
~~~

1 true and 31 false of 32 Boolean valuations.

## P008 · ObligationsResolved

All critical triggered obligations are completed, cancelled by authorized policy, or superseded with preserved provenance; deadline violations create explicit escalation events.

Basis · BCSO:0211; BCSO:0446; BCSO:0209

~~~text
P008 = critical_closed_with_provenance & (~deadline_breached | escalation_recorded)
~~~

3 true and 5 false of 8 Boolean valuations.

## P009 · Recovered

Viable throughout the declared persistence horizon AND RecoveryCriteriaMet AND ReserveAdequate AND CompensationWithinSustainableBand AND BurdenAcceptable AND ResidualDeficitAcceptable AND ObligationsResolved AND Safety AND Robustness.

Basis · BCSO:0165; BCSO:0235; BCSO:0044; BCSO:0161; BCSO:0226; BCSO:0209

~~~text
P009 = viable_throughout & P001 & criteria & P005 & sustainable_compensation & acceptable_burden & acceptable_deficit & P008 & safety & robustness
~~~

1 true and 1023 false of 1024 Boolean valuations.

## P010 · ApparentRecovery

The visible manifestation or headline function has normalized, but Recovered(...) is FALSE or UNKNOWN because sustainability, reserve, burden, residual deficit, obligations, safety, or robustness criteria remain unmet or unresolved.

Basis · BCSO:0235; BCSO:0171; BCSO:0094; BCSO:0095; BCSO:0209

~~~text
P010 = normalized & ~known(P009)
~~~

1 true and 3 false of 4 Boolean valuations.

## P011 · Recurrence

A defined dysfunction or failure reappears after a period meeting declared recovery/remission criteria within the profile-defined surveillance horizon.

Basis · BCSO:0162; BCSO:0209

~~~text
P011 = failure_reappeared & (prior_recovery | prior_remission) & within_surveillance
~~~

3 true and 13 false of 16 Boolean valuations.

## P012 · MappingEntitled

The mapping kind, TM level, validation vector, boundary conditions, evidence, counterexamples, governance state, and consequence class meet the minimum profile contract for the proposed use.

Basis · BCSO:0205; BCSO:0211; BCSO:0212; BCSO:0213; BCSO:0217; BCSO:0209

~~~text
P012 = mapping_kind & maturity_sufficient & validation_vector & within_boundary & P006 & counterexamples_addressed & governance & consequence_permitted
~~~

1 true and 255 false of 256 Boolean valuations.

## P013 · ReplayValid

Pinned versioned inputs, mappings, rules, policies, authorities, and deterministic adapters reproduce the material normative output within declared tolerance.

Basis · BCSO:0182; BCSO:0109; BCSO:0204; BCSO:0218; BCSO:0298

~~~text
P013 = pinned_inputs & pinned_mappings & pinned_rules & pinned_policies & pinned_authorities & pinned_adapters & replay_within_tolerance
~~~

1 true and 127 false of 128 Boolean valuations.

## P014 · VersionClosed

The ontology, profile, program, policy, model, adapter, evidence transformations, and dataset versions material to the decision are resolvable and reconstructable.

Basis · BCSO:0182; BCSO:0109; BCSO:0204; BCSO:0218; BCSO:0298

~~~text
P014 = ontology_resolved & profile_resolved & program_resolved & policy_resolved & model_resolved & adapter_resolved & evidence_transforms_resolved & dataset_resolved
~~~

1 true and 255 false of 256 Boolean valuations.

## P015 · NoSilentSemanticLoss

A compiler or adapter may mark a construct preserved only when target semantics support it; weakened, external, or unsupported constructs must be declared and cannot silently inherit source authority.

Basis · BCSO:0205; BCSO:0214

~~~text
P015 = ~unsupported_preservation & (all_preserved | (losses_declared & ~inherited_authority))
~~~

5 true and 11 false of 16 Boolean valuations.

## P016 · SafeAbstentionRequired

A consequence-bearing action must abstain or escalate when required evidence, integrity, authority, monitoring, or mapping entitlement is UNKNOWN or insufficient and no explicit safe exception is defined.

Basis · BCSO:0174; BCSO:0181; BCSO:0183; BCSO:0209

~~~text
P016 = consequential_action & ~known(authorized_safe_exception) & ~known(P006 & integrity & authority & monitoring & P012)
~~~

31 true and 97 false of 128 Boolean valuations.

## P017 · ReassessmentRequired

Nonresponse, adverse response, paradoxical response, response outside the expected temporal window, implementation failure, or material new evidence reopens the maintained differential according to profile rules.

Basis · BCSO:0150; BCSO:0114; BCSO:0437; BCSO:0115; BCSO:0132; BCSO:0147; BCSO:0227; BCSO:0209

~~~text
P017 = nonresponse | adverse_response | paradoxical_response | outside_window | implementation_failure | material_evidence
~~~

63 true and 1 false of 64 Boolean valuations.

## P018 · MechanismMatched

The intervention target and rationale are explicitly linked to a maintained mechanism or policy relation whose evidence and decision threshold (BCSO:0130) satisfy the profile; proxy improvement alone is insufficient.

Basis · BCSO:0133; BCSO:0114; BCSO:0130; BCSO:0139; BCSO:0140; BCSO:0209

~~~text
P018 = target & rationale & maintained_link & evidence_threshold_met & ~proxy_only
~~~

1 true and 31 false of 32 Boolean valuations.
