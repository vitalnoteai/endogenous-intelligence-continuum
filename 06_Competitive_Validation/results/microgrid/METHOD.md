# Exact-controller revision and sustained-capacity contract

## Engineering objective

The original direct HiGHS backend improved source-model objective quality but used more CPU than the source's discrete beam search. This revision addresses measured implementation overhead without changing the authored model, constraints, assets, forecast information or objective. The earlier source, adapters and outcomes remain unchanged.

The implementation retains a HiGHS model between decisions. Updates change current state, forecast demand, source availability, variable bounds and the objective constant. The same constraint matrix and objective coefficients are reused. Changes outside the cached bounds or profile cause a counted rebuild. No forecast-window extension, new hardware, hidden future demand, external training or privileged observations are introduced.

## Analytic certificate

Let E be maximum reserve, P source capacity, M discharge rate, k burden added per unit discharged, and L source-capacity loss per unit burden. The source stage penalty is

\[
30u_c/P+2u_r/P+3.2Lb_{t+1}/P+1.2(1-r_{t+1}/E)+0.12m_t/M.
\]

Consider a state with full reserve. Construct the no-action path, with natural burden decay and zero discharge/recharge. If this path can meet critical demand at every step of the five-step forecast, and

\[
1.2/E+3.2Lk/P+0.12/M\ge 2/P,
\]

then zero action across the horizon is globally optimal for the stated model.

Why: any competing action path has burden at least as large as natural decay, so it cannot improve available baseline supply. The no-action path serves all critical demand. Relative to that path, extra routine service at any step is bounded above by discharge at that step. Every discharge unit costs at least 1.2/E in current reserve penalty (simultaneous recharge is forbidden), 3.2Lk/P in current added burden, and 0.12/M in mobilization. The combined cost is no smaller than the maximum routine-shortfall benefit. At non-discharge steps, recharge consumes source supply and cannot improve the full-reserve no-action path. All remaining penalty differences are nonnegative. Positive discounting preserves the inequality across the horizon.

For the selected common profile, the discharge penalty bound is 0.08640 per MWh and the routine-shortfall coefficient is 0.083333 per MWh. This proof also covers routine-only overload. It does not cover an initial partly empty reserve or a forecast critical shortage; those cases are solved by the unchanged full mathematical program.

Floating-point state comparisons use a 1e-10 tolerance, well below the 2e-5 independent mapping guard. The returned action plan always passes the native physical transition checks. The model remains the source author's hypothetical burden model; this proof is not a physical law of batteries.

## Development check before freeze

Forty-two prespecified development states covered normal and overloaded demand, partial reserve, source loss, and burden-clamped available generation, plus 36 states from an unused native development trajectory. Each revision optimum was compared to a separately rebuilt original direct HiGHS optimum. Maximum objective discrepancy was 3.56e-14; 28 plans used the certificate. Raw development receipts are in development/revision_equivalence.json. This development result is separated from the new frozen study.

## Frozen confirmation and sustained capacity

The study protocol freezes eight new stochastic seeds and four deterministic 72-hour sustained-demand cases. All three methods run on identical physical assets and the same five-step forecast. All use a 20-second wall limit per decision and actual CPU/latency is measured. The constant offered loads are 20.4, 24.0, 27.2 and 37.4 MW. Critical and routine demand scale together; source capacity, storage, charge/discharge limits and initial reserve remain fixed.

A sustained case qualifies only if both critical and routine shortfall are at most 1e-6 MWh in total, ending reserve is depleted by no more than 1e-6 MWh, and maximum conservation residual is at most 1e-6. A 24 MW source with no external input and no net reserve draw cannot supply more than 24 MW indefinitely. The contract makes that resource ceiling explicit instead of treating a temporarily drained reserve as higher sustainable capacity.

Every revised controller trajectory is replayed independently using the full PyPSA representation. Optimality spot checks occur after timed execution and cannot feed control decisions. Confidence intervals apply only to independent stochastic seed blocks, not to hourly observations or deterministic load points. No parameter tuning follows the freeze.

## Replay scope

The owner's private execution package retains the pinned environment specification, source snapshots, new controller, complete native and PyPSA replays, and frozen protocols. Its runner creates a fresh output directory and preserves the earlier records. This public subset supports arithmetic recalculation from the exported result tables and inspection of the method; it does not redistribute the complete proprietary model.
