# Full service and reserve recovery in D02, D03 and D04

The historical “ontology” and “matched conventional” predictive controllers share a search routine. For the [original-demand comparison](protocol.json) we implemented [independent branch and bound](reference.py) for the same five-step discrete forecast score. Nonnegative remaining cost makes pruning admissible. One exhaustive unpruned search per profile checks the pruning. The reference solves the forecast problem exactly. It has no realized future information.

At original demand the 36 traces each require more service than total source inflow even with zero wear and lossless storage if the starting reserve must be restored. The original beam incurred 25.99 more critical request-hours on average than the exact solver in D02 (paired 95% interval 19.13 to 32.85). D03 and D04 tied on missed critical work. The native search left 151, 80 and 57 strict forecast score gaps respectively. None met the service and protection gates. [All decisions and shortfalls](findings.json)

## A constructive feasibility test

The [second protocol](feasibility/protocol.json) asks whether all work can be served immediately and every one of the last four intervals closed with full stock and capacity loss at most 8% of rating. Immediate service is an additional condition on D02. Let D denote critical plus routine offers, A = max(0, Cf − λB) usable production, R stock, K storage capacity, M release rating and G recharge rating. The [operator](feasibility/boundary.py) takes the following actions.

- Release m = max(0, D − A). If m exceeds M or R, the prefix fails.
- Charge g = min(G, max(0, A − D), (K − R)/η).
- Set R′ = R − m + ηg and B′ = ρB + βm.

Assume one store, nonnegative coefficients, 0 < η ≤ 1, no simultaneous charging and release, fixed exogenous inputs and no reward for surplus service. Start from equal states. If this rule has at least as much stock and at most as much wear as another qualifying policy, it has at least as much usable production. Serving the same demand requires no larger release. Hence its next wear is no higher. The greatest possible next stock is min(K, R − max(0,D − A) + η min(G,max(0,A − D))). This function is nondecreasing in both R and A, and the rule attains it. Induction proves the bound for every prefix. A failed rate, stock or final recovery check rules out a fully served alternative under these assumptions. Queued service after a missed deadline and networks with several stores require different proofs.

We bracketed each trace’s feasible common load multiplier to within 10⁻⁹ using rational arithmetic. **All 72 original loads exceeded the bound.** At 99% of each lower endpoint, the tested workloads ranged from 54.49% to 74.91% of original demand. A crossed intervention gave both controllers the same choice set within each row.

| Available actions | Five-step beam | Immediate service, then reserve restoration |
|---|---:|---:|
| Original grid | 0/72 | 9/72 |
| Grid plus continuous deficit and spare-capacity action | 0/72 | 72/72 |

The latter includes 36 fresh cases. Extra recharge raised conversion losses, including a rise from 0.118 to 1.806 MWh on average for the fresh microgrid cases. The [full traces](feasibility/traces.json.gz) preserve all 10,368 decisions. These three synthetic profiles share one kernel. Reduced-load feasibility demonstrates a mechanism only. [Original-demand architecture tests](../../mechanisms/README.md) retain every offer.

[Prior research on storage scheduling](https://arxiv.org/abs/2006.16979) motivates separating energy sufficiency from deliverable power. Scientific priority for this rule has not been established.

Run `python -B check.py` and `python -B feasibility/check.py` here. To regenerate both experiments with the authenticated source ZIP, run `python -B execute.py $bundle` then `python -B feasibility/measure.py $bundle`. The first replay excludes varying host timings from numerical equality.
