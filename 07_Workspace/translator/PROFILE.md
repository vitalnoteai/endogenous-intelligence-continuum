# A computable target of the global relation

The target is a software reasoning service with a verification queue. A controller can reserve shared workers, apply a correction signal and observe the service. The question is which measurements suffice to choose among proposed changes while meeting a written set of requirements in every compatible case. Inputs, alternatives, gains, units, limits and cost are assumptions supplied by a profile. The compiler receives no labelled decisions.

## Binding the two maps

For a source identifier i, an operator is a typed partial function on named ports. A **binding** specifies the identifier, a unique output, and an expression in earlier ports. The library of bindings is open to all 880 identifiers. Multiple operators may implement different aspects of one identifier. Binding an equation does not settle the remaining source obligations. Instance claims use the separate evidence judgement in the [derivation](DERIVATION.md).

The target algebra uses exact rationals, Booleans and finite names. Numbers have no implicit conversion to Boolean. Addition, subtraction, multiplication, division by nonzero inputs, extrema, unary negation, comparison and the Boolean operations have their ordinary meanings. An invalid expression, free variable, conflicting writer or undefined operation rejects the profile. A time-indexed recurrence is unrolled with an explicit initial state, including separate ports for observations and estimates. A cycle without an initial value is not a recurrence.

A conditional requires a Boolean guard and two defined expressions of the same type. Both branches are checked. Let x include the case, shared inputs and the action parameters. For equations in order let

$$
V_0(x)=x,\qquad V_{j+1}(x)=V_j(x)\cup\{y_j\mapsto e_j(V_j(x))\}.
$$

Each step has exactly one extension by functionality and freshness of the output. Induction gives a unique simultaneous solution of the entire triangular system. Substitution thus eliminates the temporary ports without changing any output. The evaluator substitutes exact values and records the intermediate results. It never runs text as Python.

For each alternative solve one shared flow problem (including deadlines). Plug its delivered amount into the same environment as the expressions. For facts bound to expression outputs, use the computed Booleans. Discharge the applicable scoped evidence judgements and required predicates. Take the conjunction of the resulting goals. The surviving set in each world is exactly the fiber of this relation over that world, by the two inductions in [the proof](DERIVATION.md). An allocation is recourse **after** the work arrives. Only the action, which fixes available resources and routes before arrival, is chosen under hidden demand. A workflow requiring irrevocable per-job allocations must encode those commitments in the action itself.

Abstract eliminates unobservable ports jointly and minimizes the measurement subset. Realize compiles the surviving intersections to a test graph over the retained ports. Only measurable pre-action inputs enter that graph. Uncertainty represented by alternative laws is carried by different values of exogenous parameters. A fixed instance of this construction proves nothing about worlds omitted from the profile.

## The class operators

[The operator table](operators.tsv) supplies one finite question per class. The question is chosen by the software profile. It is not the definition of membership in the ontology. For example, BCSO:0087 asks whether there is a fault with no manifestation. BCSO:0260 checks consistency on the factual branch. BCSO:0374 checks whether a supplied sensitivity s on a nonempty sample satisfies s(hits+misses)=hits. BCSO:0825 asks for external evidence concerning novelty, usefulness and independent verification. Its truth table alone can never establish those facts.

For each class i let T_i be its condition and B_i a binding of all free ports to in-scope names. Then the result is T_i(V∘B_i). Type inference starts at a Boolean result. Conjunction, disjunction and complement demand Boolean inputs. Arithmetic and ordered comparisons demand quantities. In the table equality compares quantities or numeric identifiers. Every occurrence of a given name has to have the same type. Substitution of names cannot insert code. Induct on the syntax tree to see that evaluation after binding agrees with evaluation in the pulled-back environment.

For every port p take two valuations agreeing on all other ports with different results. Such a pair proves that p is effective. Exhaust the Cartesian product of the two Boolean values and a small integer test domain for each numeric coordinate to find these witnesses. The witnesses prove nonconstancy and sensitivity, not agreement with all physical systems. A falsified table condition can block a goal even when the record is well formed. Conversely passing a condition never discharges unrelated parts of the record.

The global integration test binds all 880 conditions to distinct input ports, requires their conjunction, and substitutes one local counterexample at a time. The changed input must change the joint outcome. This verifies wiring and observability of each condition in the common evaluator. The independent shared-service example below tests interactions via shared quantities. Neither experiment interprets a collection of test vectors as observations of a live system.

## One connected application

All time indices below are service ticks. Units are declared by the example. The assumed horizon includes the final deadline. Let u be requested correction, l its cap, a the actuator scale, r the fraction arriving, t the request time and δ the delay. If t+δ misses the window the useful signal is zero. Otherwise it is x = r a min(max(0,u),l). For delivered signal x, use engagement x/(x+k) with k positive, forwarded through a gain g to the retained trace m. Thus m′ = m + gx/(x+k). A pre-specified minimum on m′−m expresses the improvement required in the software model. The uncorrected potential response is m. This is a structural assumption. A separately measured change is checked against its own threshold. The algorithm does not infer an actual effect from the order of events.

For two cohorts let p and q be their observed fractions in development and use. For Bernoulli membership the total variation distance is |p−q|, since the complementary probabilities differ by the same magnitude. Bound that distance before relying on the extrapolation. Apply a loss bound including correction effort and collateral damage. Apply remaining boundary, fault, provenance, authority, follow-up, measurement, routing and queue constraints simultaneously. A controller that restores visible throughput but leaves the reserve below its protected floor is rejected. Checks of different functions cannot each spend the same worker.

The machine-readable profile gives each equation and all its inputs. Each of the 28 modules has a separate perturbation. For the application to pass the integration test every perturbation must change an intermediate result in the associated module and remove a previously feasible action in the joined problem. The perturbations live only in the verifier. They are local witnesses, with no extrapolation to the unbound laws of other classes or to humans.

This model is for offline engineering. A true result means feasibility under supplied assumptions. No account action, deployment, care decision or modification of a running learner follows from a graph leaf.

## A global budget question for the recorded EIC campaigns

Take the three [P8 service campaigns](https://github.com/vitalnoteai/endogenous-intelligence-continuum/blob/bd7b90ef355803872c13cf4861ae7a2cafc28184/07_Workspace/verification/p8/RESULTS.md). The counterfactual here is an accounting change. Place the 30 domain workloads with the same group number under one shared measurement budget, without pooling domain-specific outcomes. There are 128 groups. For domain d, group g and method a, let q be the submitted query count at each of its three sites, and f the registered preparation cost. Charge a setup per site. Preserve the separate output units and compare them only within a site. In 128ths of a credit, the group demand is

$$
D_{dga}=f_{da}+128\sum_{s=1}^{3}(1+q_{dgsa}).
$$

No domain's task performance may fall to pay for another domain's gain. Require exact agreement of the native outcome, setting, artifact and forecast across methods, with no reported violations. Use no score labels as inputs to the budget calculation.

Assume all services can draw from one lot, with no carry-over between groups. Before seeing g, the smallest budget covering every registered group is

$$
B_a=\max_g\sum_d D_{dga}.
$$

Necessity follows by taking the maximizing group and summing its 30 demands. Sufficiency follows by assigning those demands directly. Test both statements through the actual translator by offering capacities B and B−1, retaining no group identifier or measurements, and replaying all 128 groups. For each method confirm the per-domain totals against the separate archived report after calculating them. The original single-batch design charge is 33 credits. Parent and child charges follow the previous and current cumulative preparation logs. This verifies a new joint accounting result on pre-existing observations. It does not rerun or train the learner. Simultaneity, the common pool and the single-tick delivery window are explicit hypothetical assumptions.
