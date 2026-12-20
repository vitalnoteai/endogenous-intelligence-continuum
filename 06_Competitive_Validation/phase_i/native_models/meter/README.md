# Complete-process measurements for eight native probes

The parent launched each native reference-and-contrast pair twice, once in forward domain order and once in reverse order. **All 16 fresh paired outputs matched their frozen JSON files byte for byte.** Each child produced both arms. The two observations per domain give a measured range on one shared host. [Raw counters and numerical identities](receipt.json)

| Domain | Wall time, s | User + kernel CPU, s | Peak working set, MiB |
| --- | ---: | ---: | ---: |
| D13 grid | 1.663–24.428 | 1.594–1.984 | 140.63–140.69 |
| D14 data center | 1.497–15.024 | 1.281–1.609 | 130.11–130.55 |
| D15 battery | 0.377–1.825 | 0.266–0.359 | 40.86–41.00 |
| D16 semiconductor fab | 2.807–4.341 | 2.562–2.594 | 155.48–155.74 |
| D17 manufacturing | 0.507–1.494 | 0.422–0.672 | 55.02–55.34 |
| D18 life support | 0.400–1.141 | 0.297–0.328 | 39.35–39.60 |
| D28 telecom | 1.754–6.570 | 1.547–1.656 | 144.12–144.28 |
| D30 settlement | 0.974–1.382 | 0.859–0.953 | 64.64–64.67 |

The host ran Windows build 26200 and Python 3.14.3 on an AMD Ryzen 5 8400F with 6 cores, 12 logical processors and 16,820,785,152 bytes of physical memory. Each run inherited access to all 12 logical processors. OpenMP, OpenBLAS and MKL each received a one-thread setting. The meter ran one child at a time with a 120-second timeout. Other machine activity, processor frequency and OS caches could vary. For D13, the two wall times differed by more than 22 seconds while the two CPU times differed by less than half a second. These observations cannot isolate the source of that difference.

The parent measured elapsed time from process creation through exit and pipe completion. The child verified and extracted its native archive, imported dependencies, executed both arms, cleaned up temporary source and serialized the output. Windows `GetProcessTimes` supplied kernel and user times in 100-ns units. `K32GetProcessMemoryInfo` supplied peak resident working set. Each child waited at a startup barrier until the parent placed it in a Windows Job. The parent confirmed that exactly one process ran in each job. The parent performed host discovery, outer-file verification and output comparison outside the timing window.

The other 22 domains use a separate binding-execution window that excludes staging and imports except when the binding calls them. These windows answer different questions. Per-arm execution times, sustained capacity, electrical consumption and monetary cost remain unmeasured here.

An initial attempt stopped during extraction when the local volume filled. A second attempt using a WSL RAM share failed to extract a long D13 archive path. Neither attempt produced a complete accepted paired output. All rows above came from a fresh two-pass sequence on local Windows storage.

## Reproduction

Use the native environment recorded in the [paired-probe report](../central/README.md). The measurement command requires Windows and the original owner bundle. The standalone checker recomputes the numerical identities and validates case coverage, Job membership, counter conversions, timing limits and inherited affinity.

```text
python -B measure.py PATH_TO_BUNDLE NEW_RECEIPT.json
python -B check.py NEW_RECEIPT.json
python -B check.py receipt.json
```
