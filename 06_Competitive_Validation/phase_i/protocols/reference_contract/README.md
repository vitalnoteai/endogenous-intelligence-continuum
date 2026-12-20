# D06 external 28-day strength prediction

**102 external recipes are frozen and unscored.** The input generator compared all 103 UCI Concrete Slump Test rows with all 425 recipes in the native strength bank using only ingredient masses. One component, external row 15, overlapped the source within 1 kg/m³ in every ingredient and was excluded. The remaining 102 rows form 102 distinct components at that tolerance. This radius exceeds the maximum ingredient rounding difference of approximately 0.05 kg/m³ found in the source cross-check. [Source cross-check](../../input_evidence/measurements.json) · [UCI external dataset and license](https://archive.ics.uci.edu/dataset/182/concrete+slump+test)

The candidate executes the original strength-model selection function. The reference chooses among four fixed upstream LightGBM 4.7.0 configurations using the identical native training and validation split. Each arm gets the same ingredient columns, four fits, one CPU, a 2 GiB process memory limit and 900 seconds. A software smoke test trained both arms on the original development rows and requested a prediction only for one invented ingredient vector. It never opened the evaluation file. [Comparison specification](protocol.json) · [Source and input commitments](seal.json)

The primary endpoint is the paired reduction in mean absolute prediction error in MPa, weighted equally across recipe components. The lower two-sided 95% bound must exceed 3.5 MPa. We selected this demanding margin because it spans the full single-test shortfall allowed at a specified 35 MPa strength under ACI's cited acceptance criterion. ACI addresses cylinder tests. The model-error margin is a design choice. [ACI strength acceptance criteria](https://www.concrete.org/frequentlyaskedquestions.aspx?faqid=13)

The scorer separately reports prediction bias, errors near and away from the 35 MPa target, false accepts, false rejections and the maximum strength shortfall among accepted decisions. It also reports accepted strength shortfall averaged over all offered recipes. CPU time, wall time and peak process memory are reported per arm. Worsening an observed decision safeguard is reported even when the primary margin passes. Electricity, emissions, lifecycle costs and production service require additional meters and prospective operating conditions.

Both UCI releases have the same creator. The recipe audit establishes separation from the native bank under the stated feature rule. Batch identity, curing and specimen geometry, independence across sites, private novelty, production decision costs and commercial-product leadership remain unverified. The challenger here is upstream LightGBM. No SmartMix version or execution artifact was found in the registered D06 ZIP.

## Reproduction

Use Windows x64 and the Python and package versions in `protocol.json`. The worker enforces processor affinity, the Windows job memory limit, offline operation and the pinned versions. The data generator fetches the 3,504-byte UCI ZIP or accepts a local copy with `--external-zip`. The authenticated original D06 ZIP and the enclosing thirty-system owner ZIP are both supported.

```text
python -B evaluate.py verify PATH_TO_OWNER_ZIP
python -B evaluate.py smoke PATH_TO_OWNER_ZIP
python -B check_contract.py
```

For a future independent evaluation, the custodian runs `evaluate.py predict PATH_TO_OWNER_ZIP --output NEW_PREDICTIONS.json` and commits its SHA-256 to an independent, timestamped record. The scoring step then takes `evaluate.py score PATH_TO_OWNER_ZIP --predictions NEW_PREDICTIONS.json --predictions-sha256 ESCROWED_DIGEST --output NEW_SCORES.json`. Predictors receive projected ingredient records only. No external decisions or scores were generated while preparing this protocol. The public outcomes remain discoverable outside the worker, so independent execution and custody are required for a blinded claim.
