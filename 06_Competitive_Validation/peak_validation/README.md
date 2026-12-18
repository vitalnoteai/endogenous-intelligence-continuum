# Peak-capacity evidence assessor

This is completed software for checking a demanding claim: all 30 research domains must demonstrate a strictly better registered performance vector against every named comparison target at sustainable peak operation. It is **not evidence that those experiments have been performed**.

The current result is **ALL_DOMAIN_PEAK_SUPERIORITY_NOT_ESTABLISHED**. The register contains 30 domains, 31 named target implementations and 38 separately mapped public reference rows. No public reference row is treated as a product execution. Candidates retain their unresolved current-leadership, exact-build and whole-product task-match status.

## What is delivered

- `domain_contracts.json` and `.csv`: 30 explicit proposed contracts, including capacity units, duration, workload, resources, quality, follow-up, exact-version requirements and coverage.
- `peak_assessor.py`: executable receipt, trace, peak-bracket, independent-cluster and all-domain gates.
- `receipt.schema.json` and `trace.schema.json`: machine-readable data structures. A schema-valid document can still fail every evidence gate.
- `reanalyse_existing.py`: executable read-only reanalysis of actual D03 and D13 source runs.
- `examples/actual_source_receipts.json` and associated traces: 22 receipts derived from existing native records. All identify simulation/component scope; none purports to be a commercial-product log.
- `existing_evidence_assessment.json` and `.md`: numerical reanalysis and its scientific scope.
- `all_domain_assessment.json`: individual failed gates and coverage outcomes.
- `test_peak_assessor.py`, `TEST_RECEIPT.json` and `software_validation.log`: software test evidence, kept separate from experimental evidence.
- `SOURCE_MANIFEST.json` and `PUBLIC_SAFE_MANIFEST.json`: paths and SHA-256 provenance.
- `CAPACITY_ASSUMPTIONS.json`: explicit public resource and balance assumptions, with hashes of the two excluded author-held simulators.

The atlas source reference is repository commit `9c0fbe073ce3776a873c9656208eeb924b6a8042`; exact consumed atlas/register contents are independently pinned by SHA-256 in `domain_contracts.json`. Durations in the register are proposed test requirements, not claims about established industry standards. Domain safety/quality limits and current product versions remain explicitly unfrozen where the available evidence does not establish them.

## Run

From this directory in the current evidence tree:

```bash
python build_contract_register.py
python -m unittest -v test_peak_assessor
python reanalyse_existing.py
python verify_package.py
python peak_assessor.py --receipts examples/actual_source_receipts.json --output all_domain_assessment.json
```

The checker, tests and public reanalysis use the Python standard library. The included `shared/benchmark_evidence.py` supplies the existing `cluster_summary`, which implements equal-weight independent-cluster bootstrap calculations. No imports or native records outside the public repository are needed for those operations. The newly authored solver adapter is retained as archival implementation provenance and is not imported by the reanalysis. No original proprietary domain simulator or restricted commercial-solver evaluation is read or distributed by this package.

`build_contract_register.py` reads `../../03_Data/Thirty_Domain_Atlas.csv`, the included `named_target_mapping.csv`, and `../public_comparison_register.csv`. The named-target file preserves the earlier candidate mapping; it is not an independent market-leadership certification. `reanalyse_existing.py` reads the included `native_evidence/physical` and `native_evidence/grid_matrix_reuse` records. `PUBLIC_SAFE_MANIFEST.json` enumerates the exact inputs, outputs and source hashes. `COPY_INTEGRITY_RECEIPT.json` records the initial byte-identical copy, and `verify_package.py` checks that every archived native file still matches it after the public-tool path changes.

The original `systems_experiment.py` and `grid_engine.py` simulators are deliberately omitted under the repository's rights-and-access rules. Their recorded hashes are author-held provenance and are **not verified against source bytes in this public checkout**. Public recalculation checks released inputs, trajectories, reported residuals and output comparisons. It does not reproduce the complete original models. The verifier separately counts publicly verified artifacts and excluded source hashes, and rejects accidental inclusion of either original simulator.

## Evidence contract

Each receipt identifies the exact executed product/release/build, user or comparator role, domain and named target. It references the original run output, execution-identity records, independent-unit records, and normalized trace by file path and SHA-256. The normalization program is also identified. Frozen manifests describe the common workload family, resources, information available to each system, budget and measurement definitions. Those manifest files must exist and hash-match; equal strings alone are insufficient.

The contract must be frozen before execution. A receipt must match that frozen contract and the exact version selected for its own arm. The user implementation and comparator naturally have different product builds; each must match its own registered build. Current task leadership and complete-product task match need primary records. A model component, public marketing figure, fixture or historical source simulation cannot pass the product-origin gate.

The user's implementation may be an actual executable research prototype. Its receipt uses `research_prototype`, `actual_system_run` and `whole_system`, with the same identity, raw-record and resource requirements. The comparator must be the actual named product. A simulated physical component remains simulation evidence even when its code genuinely executed.

Every chronological interval records offered work, actual completed work, quality-qualified completions, backlog, reserves, costs and domain quality measurements. The assessor recomputes capacity from **qualified completions divided by observed elapsed time**, in the domain's registered units. It never substitutes an offered-load multiplier or a reported percentage improvement.

The sustained-load gate requires enough contiguous observations for the registered post-warmup duration, full load, finite numbers, declared quality limits, no growing backlog, and no terminal reserve depletion. Normalized SOC cycles are a narrow optional mode: the state must actually be normalized SOC, every registered cycle closes without depletion, and the complete trace is partitioned into at least three cycles. Describing a depleted energy stock as a cycle does not qualify it.

## Peak, coverage and statistical interpretation

A highest tested successful load alone is a **tested lower bound**, not a demonstrated maximum. The checker requires an actual, sufficiently long, higher-load failure/saturation case. Short failed probes cannot supply the upper bracket. A capacity monotonicity justification for the frozen workload family must be supplied before a product-level bracket can qualify; a finite grid by itself cannot establish a global maximum for a nonmonotonic system.

For a conservative capacity comparison, the user's observed sustainable lower bound is compared with the competitor's observed failed upper load. This prevents a coarse load grid from claiming a win by under-testing the competitor. The upper value is labeled failed offered load, never delivered throughput. Checked analytical bounds can separately settle a model comparison, as in D03; an arbitrary declared bound in a product receipt is not trusted by this implementation.

The statistical function reuses the existing cluster bootstrap. Repeated operating cycles do not become independent experimental units. Each comparison needs the registered number of independent paired clusters. The current proposed contracts require eight; that is an explicit design choice, not a universal statistical sufficiency claim. Bonferroni allocation spans every registered domain/comparator/vector component, with sufficient bootstrap draws to resolve the allocated tails. These remain approximate bootstrap confidence statements, not exact finite-sample guarantees.

All registered vector components must demonstrate a positive lower confidence bound above their frozen margin. A cost deterioration cannot be hidden behind an output improvement. A bounded metric at a comparator's 100% ceiling produces `STRICT_SUPERIORITY_IMPOSSIBLE_AT_COMPARATOR_CEILING`; the code does not quietly convert the requirement to noninferiority. The proposed vector contains capacity, quality fraction and cost per qualified completion. Any goal revision must be explicit and frozen before new evaluation.

All 30 domain IDs and every named target must be present. The declared 31-target list prevents dropping a second target from a domain. The 38 public rows remain contextual references. They include case reports and measurements that may concern different products or subtasks, so their presence cannot satisfy executable target coverage.

## What the actual reanalysis establishes

### D03 microgrid

The reanalysis reads four demand levels for each of three methods, each with 72 actual one-hour state transitions. It recomputes service from arrivals and recorded misses and checks reserve and conservation traces against the native summaries. Each method serves 24 MW continuously for the 72-hour observation, delivers 1,728 MWh and preserves its initial 28 MWh reserve. Each fails to serve all 27.2 MW demand. The 37.4 MW cases also deplete reserves and fail sustainable qualification.

The public assumptions record states the author-reported conservation identity:

\[
\text{served}+\text{idle}+(1-\eta)\,\text{charge}
=\text{available source}+R_{\mathrm{start}}-R_{\mathrm{end}}.
\]

Conditional on that identity, at most 24 MW source, nonnegative loss and no net reserve depletion, mean service is at most 24 MW. The released trajectories show all three methods at that fixed-resource bound. Classification is `OBSERVED_CAPACITY_TIE_CONDITIONAL_24MW_BOUND`. The resource parameters and trajectory values are publicly recalculated; implementation of the balance inside the excluded source is not independently verified here. New generation assets or different assumptions could change the bound. No physical controller or complete commercial microgrid product was executed.

### D13 national-grid component

Ten recorded static dispatch cases cover two configurations and five offered-load factors. Every cold/matrix-reset pair has equal recorded physical outputs and passing recorded LP primal-check flags. Public reanalysis compares those values; it does not rerun the excluded grid model or independently reconstruct its LP constraints. Both configurations serve the 957 GW offered snapshot at factor 1.5. At factor 2, offered demand is 1,276 GW, while service is about 973.869 GW and 974.085 GW, respectively.

Those are static optimization snapshots. The author-reported interpretation of the 24-hour parameter is a battery discharge-power constraint, not a measured 24-hour trajectory. No terminal SOC history or whole-grid product execution exists in these runs. Classification: `SUSTAINED_PEAK_CAPACITY_NOT_ESTABLISHED`.

## Limits of a software proof checker

Hashes show whether captured bytes changed. They cannot authenticate a vendor, prove a site's independence, establish that a selected competitor is the market leader, verify an external sensor, or eliminate omitted workload confounding. The assessor checks that the required primary records are supplied and internally consistent; substantive review of those records remains necessary. Even a future passing report is labeled `ELIGIBLE_UNDER_DECLARED_CONTRACT` rather than unconditional scientific proof.

The current tests use explicit software fixtures. A positive fixture result tests a mathematical or physical gate in isolation. Fixture receipts are categorically barred from empirical product qualification. The actual examples preserve their narrower model scope and all failed commercial-comparison gates.
