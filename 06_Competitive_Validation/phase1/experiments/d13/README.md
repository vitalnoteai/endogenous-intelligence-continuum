# D13 dispatch component on a public power-flow case

The published D13 matrix-reset adapter, persistent native HiGHS and GLPK attained the same dispatch cost on every feasible load tested. PYPOWER's independent PIPS interior-point DC-OPF agreed at catalog demand and at 95% of the static limit. The adapter's source hash is unchanged from the D13 protocol. The experiment transfers this component to the 30-bus, six-generator `case30pwl` network with its published piecewise-linear generation costs and thermal limits. [PYPOWER](https://pypi.org/project/PYPOWER/5.1.21/) · [HiGHS](https://highs.dev/) · [GLPK](https://www.gnu.org/software/glpk/)

## Baseline outcomes

The nameplate test demand was 189.2 MW. Maximizing the common load multiplier produced a **static no-shedding limit of 259.5330908 MW**. GLPK and SciPy's HiGHS implementation agreed within 3 × 10⁻¹⁵ on the multiplier. The reconstructed dual upper bound agreed with the primal result to reported precision. The model has no chronological storage, ramping, unit commitment or forced outages. It provides a steady-state benchmark for the solver component. [Capacity check](run-02/capacity.json)

Each arm handled 72 solve calls. These are eight timing repetitions of nine steps across three fixed profiles. Treat repeated calls on the same inputs as repeated measurements of those inputs.

| Arm | Simplex iterations | Local call time, ms | Status at 1% overload |
| --- | ---: | ---: | --- |
| D13 matrix reset | 1,480 | 74.13 | Infeasible |
| D13 cold build | 1,480 | 97.47 | Infeasible |
| Native HiGHS with retained basis | 568 | 40.55 | Unknown |
| Native GLPK with retained basis | 1,536 | 20.27 | Infeasible |

The status check failed on all eight repetitions of the same HiGHS overload case. All arms solved the immediately following recovery demand. The largest primal residual among optimal results was 7.30 × 10⁻¹¹. Their largest relative objective spread was 9.76 × 10⁻¹³. The times include each adapter's normal solve-call instrumentation. The archived D13 adapter hashes inputs and copies complete LPs and solutions on every call. The native arms use lighter instrumentation, so timing differences include those costs. [Paired observations](run-02/observations.csv) · [Checks](run-02/summary.json) · [Independent PYPOWER objectives](run-02/pypower_oracle.json)

The first attempt stopped when the benchmark harness treated a HiGHS warning as an exception. Its [partial observations](run-01/observations.csv) and [code identity](run-01/receipt.json) remain available. Run 02 records the actual API warning and model status and allows the remaining workload to finish. Both runs use the same [protocol](protocol.json).

The separately specified retry experiment retained the basis by default and reset the solver once after an indeterminate status. It classified all six overload sequences correctly and returned to optimal dispatch on each recovery step. Two of eighteen native HiGHS calls required the additional solve. The retry can consume up to two per-solve time allowances and was introduced after observing the original failure. This result characterizes an accessible alternative to resetting on every RHS update. [Protocol](retry_protocol.json) · [First and final statuses](retry-01/observations.csv)

## Reproduction

From this directory, use a Python environment with the recorded package versions. Use a fresh output directory for each invocation. The baseline command exits with status 1 when a recorded gate fails. The complete row set and summary are written before exit. Exact environment, source and protocol hashes are in the [receipt](run-02/receipt.json).

```sh
python -m pip install numpy==2.5.4 scipy==1.18.1 highspy==1.16.1 swiglpk==5.0.13 PYPOWER==5.1.21
python run.py --output replay
python check_retry.py --output retry-replay
```

The solver executions and timings were measured locally. Network outcomes and generation costs are simulated. Market-platform performance, equipment capital costs, resilience of the original national topology and sustained field capacity remain open.
