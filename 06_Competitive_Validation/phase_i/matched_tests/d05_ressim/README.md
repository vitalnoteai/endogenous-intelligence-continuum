# HEC-ResSim 4.1.2 fresh Sayers Pool replay

The unmodified USACE engine regenerated all 253 hourly NoDSOps outlet observations in the November 1993 Bald Eagle example. Every timestamp and double-precision flow value matched the archived series, including the lookback period. Mean flow was 561.067026 cfs and peak flow was 5,999.655108 cfs. The maximum absolute difference was zero. [Pointwise evidence](fresh.json)

The driver extracts a fresh copy of the hash-pinned distribution into scratch space. It reads the published outlet from the example, removes the two monthly DSS records for that outlet, and reopens the database in a separate process. That read found zero selected records. The driver then loads the base watershed and simulation event, retrieves the event’s own RSS managers, and applies the GMT offset and unit system in the event file. ResSim computed regulated flow, saved output and returned status zero. A final, separate process read both regenerated records and checked all hours. The receipt includes all 253 original and regenerated values and file hashes. [Frozen procedure](protocol.json) · [USACE release](https://www.hec.usace.army.mil/software/hec-ressim/downloads.aspx)

Run the following with Windows x86-64, Python 3.11 or newer and the original release ZIP. The release supplies its Java runtime and native libraries. The driver uses temporary storage for one extracted installation and the example watershed.

```powershell
python -B replay.py C:\scratch\hec-ressim-4.1.2-win-x86_64.zip C:\scratch\fresh.json
```

The source of the earlier headless compute failure was a workspace assembly problem. The RSS alternative could load while its parent watershed and scoped manager list were unavailable. The second attempt with the event manager list progressed to regulated-flow initialization, where a missing parent prevented the engine from reading the GMT offset. The replay provides both parent and child links. USACE documents the desktop Simulation module as the normal context for opening and computing an example. This integration calls the packaged engine in an isolated headless process. [Earlier diagnostic](../../../phase1/reservoir/execution_attempt.json) · [USACE Simulation scripting example](https://www.hec.usace.army.mil/confluence/ResSimDocs/rsum/utility-scripting-in-ressim/the-script-editor)

The native D05 archive uses 100 **annual** Nile inflows from 1871–1970. It measures human, ecological and flexible service, storage, quality-qualified reuse, evaporation, energy and cost. Its archived 1941–1970 panel had already informed design selection. The hourly Pennsylvania flood-control event verifies genuine operation of the named competitor. A paired D05 comparison still requires a common basin, time step, service constraints, initial and terminal storage, water-quality accounting, demand, resources and an independently held-out panel. [Native D05 binding](../../models/bindings.py) · [Whole-system contract gaps](../whole_system_gaps.json)

For an offline integrity check, run `python -B check.py` from this directory. It checks the saved receipt against the archived hourly vector digest, confirms the deletion and compute steps, compares every regenerated flow bit-for-bit, and recalculates the summaries. A fresh engine execution requires the release ZIP and the replay command above. [Offline verifier](check.py)
