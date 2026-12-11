# Historical resource models for D28 and D30

Both accounting models reconstruct measured quantities from existing synthetic traces. All inputs, units, source identities and numerical outputs are linked to the [findings](records/findings.json). The D28 accounting model executes the authenticated historical radio equations. The D30 accounting model reads the authenticated opening balances and design settings and reconciles saved settlement records. The separate normal operating-point controls below execute the original kernels from the supplied release bundle.

## D28 telecommunications

The unit is a network snapshot, covering two historical designs, nine operating conditions, eight seeds and three observation times. The native radio equations map offered demand, radio equipment limits, seed, time and weather to an admitted rate per operational tower. The first routing stage identifies the operational towers and independently checks their critical offers to one native rounding unit. The four recorded flows must conserve traffic at every intermediate node. The model adds the local cache service to the four routed throughputs, applies the native admitted-load cap and reconstructs the original delivered rate, cash and interruption charge for all 432 snapshots.

For a cache installation the shared headroom in Gb/s is its 1.2 Gb/s rating minus locally served cache traffic minus routed traffic that terminates there. Of 1,200 site observations, T5 was overloaded twice on the candidate design at seed 7867, hour zero. Compound conditions gave **0.155925 Gb/s** excess (12.99375%). The two-hit conditions gave **0.149688 Gb/s** excess (12.474%). In both cases remotely routed demand alone filled the installation. These exact values fall within the original half-rounding-unit bounds. The 34,786 directed-link and 1,152 shared gateway checks found zero excess. Each direction has its own transport capacity in the historical full-duplex model.

The [per-snapshot data](records/D28_cases.json.gz) bind offered and admitted rates, service class stages, each site's signed headroom, energy and modeled dollars. The packet and economic quantities are synthetic. A four-hour accounting conversion in the native cash and interruption formula does not turn three rate snapshots into a sustained-capacity trace. The independent link and sink checks do not quantify how redistributing the overloaded cache traffic would affect delivery.

## D30 settlement

The unit is a seed and historical workload, with four matched architecture and information arms, 104 workload blocks and 416 results. Each simulated case spans sixty-four 15-minute intervals. The starting system cash stock is $272 million, including $80 million in reserves. The star and hybrid both have 480 link units, with a normal global processor ceiling of 175 payments per interval. Reserve release settings, fixed charges and topology differ by architecture. The [per-arm data](records/D30_cases.json.gz) retain the workload digest, principal partition, queue and finality counts, reserve draw, fees and native recovery observation. For each arm the reconstructed total cost equals fixed cost plus charged processing plus the native simulated loss, to the cent.

The native fee is 32 cents per finalized payment plus 9 cents per traversed link. Inverting the exact charge recovers two traversals per finalized payment for every star arm. The pooled hybrid figure is 1.865711. The largest observed reserve draw was $54,126,579.03 for the star and $59,440,659.89 for the hybrid, across both information arms and all workloads. Peak terminal backlogs were 1,915 and 2,050 respectively. Recovery was unobserved before the native cutoff in 44 of 208 star arms and 42 of 208 hybrid arms. Individual timeouts are retained as null.

An independently retained original journal contains 8,430 signed balanced postings. All 8,408 finalized events reconcile by ID, principal, debit and credit accounts. The remaining 22 postings draw reserves. All 64 recorded tick totals equal $272 million. Closing balances reconstructed from the journal are $206,803,599.70 in settlement accounts, $65,196,400.30 in reserves and zero locked. This journal uses seed 31, outside the 104 matched workload blocks. Its per-event detail cannot fill missing state histories for those blocks.

The archived hub-outage routes show that the hybrid excludes an absent node while the star's processor is derated. Relative recovery under loss of the same physical hub remains unknown. The published arm records supply terminal total reserves and the terminal minimum settlement account. They do not supply complete per-bank reserve trajectories, pending reserve commitments, the duration of all unsettled obligations beyond the observation window, or acquisition and operation costs for the alternative information signal. Principal outside finality and the terminal queue includes held and other blocked instructions. Its precise subdivision is unidentified in these aggregate arm records.

## Verification

The [normal control protocol](normal_protocol.json) fixes one benign perturbation per domain. Both original normal references matched all corresponding numeric archived fields, exactly. For [D28](normal/D28.json), bypassing tower-local and routed cache-site service raised peak transport utilization from 0.623525 to 0.760400 and latency from 17.830147 to 17.982586 ms. For [D30](normal/D30.json), delaying reserve transfer by one 15-minute interval raised queue integral from 48 to 49 payment-intervals and mean latency from 3.257504 to 3.259237 minutes. Finalized volume was unchanged. Each arm was freshly executed twice. The six other finite normal contrasts have a [separate report](central/README.md).

Run from this directory with Python 3.14 and the original telecom and settlement release ZIPs. The new destination stores only numerical records. Supply the existing records directory with `--verify` for read-only reanalysis. The four tests also run against the public repository records alone.

```text
python -B run.py PATH_TO_D28_ZIP PATH_TO_D30_ZIP NEW_OUTPUT_DIRECTORY
python -B run.py PATH_TO_D28_ZIP PATH_TO_D30_ZIP records --verify
python -B test_models.py
python -B normal_pair.py PATH_TO_BUNDLE D28 normal/D28.json --verify
python -B normal_pair.py PATH_TO_BUNDLE D30 normal/D30.json --verify
```
