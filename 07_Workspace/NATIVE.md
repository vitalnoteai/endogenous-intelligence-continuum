# Fresh native experiments

The [runner](bridge/continuum/native/panel.py) executes original software from the separately supplied 183,539,316-byte source ZIP. The ZIP and extracted packages remain off GitHub. The [Phase I registry](../06_Competitive_Validation/provenance/domain_smoke/execution_registry.csv) identifies 30 profiles in 28 packages. D02, D03 and D04 share an implementation.

## Run the source check

Use CPython 3.14 and a local virtual environment. From `07_Workspace`, install `python -m pip install -r requirements-native.txt`. By default the runner reads `Thirty_System_Source_Archives(2).zip` from the user's Downloads folder. To use a different location set `EIC_NATIVE_ARCHIVE` in the server or terminal environment. Only the exact [registered release](../06_Competitive_Validation/phase_i/source_inventory/README.md) is accepted.

~~~powershell
python -B verification/native_sources.py
python -B verification/native_sources.py --seed 160875024509404
~~~

The first command uses new random seeds. The second reproduces the [saved arm-order test](verification/continuum/native-order.json). All 30 reference/probe pairs ran twice, with the order reversed in a new process. All 101 selected endpoints in each arm matched the repeat at relative and absolute tolerance 1e−9. This checks order dependence for these seeds only. Optional `--save` accepts a new output file.

The [worker](bridge/continuum/native/child.py) verifies the inner archive and kernel hashes, stages files in temporary directories and blocks network connections and child commands through Python audit events. These are trusted local Python programs. Process separation and audit events provide no OS sandbox. Each process handles one domain, with up to four processes at a time and a timeout of 480 seconds per worker.

## Experimental scope

The [adapters](bridge/continuum/native/instruments.py) specify permitted controls, selected normal scenarios and finite observation windows. Endpoint names and preferred directions come from the existing research checkpoint. No historical result is returned as a fresh measurement. The runner uses the original source functions, with new seeds or requests. Some deterministic inputs can still produce identical results. Synthetic administration, logistics, ordinary service loads and offline settlement fixtures have no authority over outside systems.

The D08 window is 48 hours because six hours can leave a county with an undefined mean. D14 tests wet bulb temperature. D23 runs 64 days so its demand change reaches the model after day 50. D26 uses a synthetic wind contrast. D29 permits the existing benign availability fixture only and rejects incident activity. D30 checks conservation, nonnegative balances and finality. D01 and D06 change the question or requirement itself.

Thirteen adapters additionally compare a recorded common input digest, sometimes covering only a subset of inputs. A shared seed by itself does not guarantee a matched workload. These are software experiments, with no claim of field validation or competitive superiority.
