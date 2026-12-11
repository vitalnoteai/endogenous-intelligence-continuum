# D13 routine dispatch LPs

**The original D13 solver and an independent GLPK reference tied to well under one cent per operating hour on all six problems.** Both met every registered feasibility tolerance, with zero modeled load shedding and zero battery dispatch in all six first-step solutions. The largest absolute objective difference was $0.000000023/h. None exceeded the prespecified $13,000/h material margin, the original model's base penalty for one additional unserved MWh over an hour. This is a penalized optimization objective, distinct from a utility bill. [Certificate](certificate.json) · [Frozen protocol](protocol.json)

The strongest feasible objective is bounded directly on these inputs. For a minimization problem, any signed equality multiplier and nonpositive multiplier for each upper inequality give a valid dual lower bound after minimizing the remaining linear term over each variable's finite box. The verifier reconstructs this bound using exact rational arithmetic on the original binary floating-point coefficients. GLPK's audited objective was within $0.00000017/h of this bound on every instance. The largest primal constraint violation across both arms was below 8.69 × 10⁻¹³ in native solver coordinates. Input and output vectors use binary floating-point, and the protocol specifies the feasibility tolerance separately from the proof of the lower bound. [Independent verifier](verify.py) · [Shared LPs](instances.json.gz) · [Returned primal and dual vectors](measurements.json.gz)

| Routine case | Offered GW | Penalized optimum bound, USD/h rounded | HiGHS wall ms | GLPK wall ms |
| --- | ---: | ---: | ---: | ---: |
| 08 h, 90% | 601.550 | 30,598,253 | 14.98 | 4.26 |
| 08 h, 100% | 668.389 | 34,492,219 | 4.85 | 3.76 |
| 08 h, 110% | 735.228 | 38,429,729 | 6.22 | 4.10 |
| 18 h, 90% | 542.619 | 27,232,165 | 5.65 | 5.21 |
| 18 h, 100% | 602.910 | 30,676,562 | 5.03 | 4.00 |
| 18 h, 110% | 663.201 | 34,187,440 | 4.87 | 3.67 |

Each case/solver received a fresh process on the same CPU, a 2 GiB Windows process limit and six solver seconds. Wall measurements include reconstruction of each solver's in-memory model. Both arms reported peak process memory near 78 MiB. Windows process CPU readings were quantized in roughly 15.6 ms increments. The six fixed cases and one timing observation per arm/case do not establish a runtime frontier.

These LPs came from the first routine solve call of the original, authenticated national-grid kernel. The generator intercepted its solver interface before solving and preserved anonymous numerical arrays. The protocol and six unsolved inputs were committed at `956f28da583f4228fc5a841c1eda816bd48fdf60`. Solver build and worker digests were also recorded before numerical execution. The reference uses GLPK 5.0 with presolve. The incumbent uses the native SciPy 1.18.1 HiGHS configuration, backed by HiGHS 1.12.0. [Build fingerprints](builds.json) · [GNU GLPK](https://www.gnu.org/software/glpk/) · [SciPy HiGHS interface](https://docs.scipy.org/doc/scipy/reference/optimize.linprog-highs.html)

Reconstruction of dispatch costs on these matrices has no material optimization headroom. Additional engineering could still alter the physical constraints, loss model, controls, reserves or recovery trajectory. Such changes define different problems and need separate, prospective comparisons against the full EMS. This experiment did not run a commercial EMS or establish AC feasibility, sustainable operating capacity, or superiority on later stages of the original dispatch.

## Reproduction

Run from this directory. Verifying the included certificate requires Python's standard library only. Regenerating the six matrices requires the original owner package and numerical stack. The registered builds, Windows x64 Python 3.14.3 and the repository's pinned Windows resource meter are required to reproduce both solver processes. The first command does not require private inputs.

```text
python -B verify.py
python -B generate.py PATH_TO_OWNER_OR_D13_ZIP NEW_INSTANCES.json.gz
python -B solve.py --output NEW_MEASUREMENTS.json.gz
python -B verify.py --measurements NEW_MEASUREMENTS.json.gz --certificate NEW_CERTIFICATE.json --write
```

The expected uncompressed instance SHA-256 is `74ea53d0094103cda8ce678058838b609f5a92e02427bf3d828cae67331cdb66`. The verifier checks all rows, bounds and cost/served-energy calculations independently. Timing and memory can vary across machines and runs.
