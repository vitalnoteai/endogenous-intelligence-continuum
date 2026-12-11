# D05 reservoir reference

The US Army Corps of Engineers distributes three completed runs of the Bald Eagle November 1993 event with HEC-ResSim 4.1.2. A read of the bundled HEC-DSS time series recovered 253 hourly Sayers Pool outflows per alternative, including lookback. The three scenarios have essentially the same mean outflow and markedly different maxima. A second extraction from the archived run summaries agrees on sample count, mean, minimum and maximum. [USACE portable release](https://www.hec.usace.army.mil/software/hec-ressim/downloads.aspx) · [Published run extraction](published_runs.json) · [DSS cross-check](dss_review.json)

| Alternative | Minimum outflow, cfs | Mean outflow, cfs | Maximum outflow, cfs |
|---|---:|---:|---:|
| NoDSOps | 242.40 | 561.07 | 5,999.66 |
| OldOps | 130.00 | 561.07 | 2,581.89 |
| WithDSOps | 231.94 | 561.07 | 2,559.57 |

The unit is cubic feet per second. These publisher-generated hydrographs concern release rules for one event. The D05 atlas reports energy, evaporation and capital differences in an aquatic recovery design. For a paired comparison, both systems need the same basin and infrastructure, inflow and demand time series, area–storage curve, evaporation model, release and flood limits, measurement period, capital and terminal stock. No registered D05 source archive was recovered in the source inventory. [D05 source record](../source/source_map.json)

To extract the archived numeric records, run the following with Python and an unchanged USACE portable ZIP. The script checks the release SHA-256 and the three packaged completion logs. The separate DSS read used the archive's bundled Java runtime and its native HEC-DSS library. [DSS reader](ReadFlows.java)

```shell
python 06_Competitive_Validation/phase1/reservoir/read_published_runs.py path/to/hec-ressim-4.1.2-win-x86_64.zip
```

## Fresh execution attempt

The unmodified `hec.rss.client.RSS` application entry point raised `java.awt.HeadlessException` on its event thread with the graphics environment disabled. Its process exit code was zero despite the exception. A separate direct call loaded the packaged workspace, alternative and hydraulic network through the 4.1.2 engine. Its standalone workspace lacked the initialized parent watershed used by the Simulation module. The engine fell back to default compute options, reported no available output and returned status 1. Neither attempt produced a verified fresh hydrograph. The receipt contains the normalized commands, log hashes and diagnostic messages. [Execution attempts](execution_attempt.json) · [USACE Simulation module instructions](https://www.hec.usace.army.mil/confluence/ResSimDocs/rsum/running-simulations-and-analyzing-results/computing-a-simulation)

The following Windows command recreates both probes using an extracted copy of the pinned release and a writable scratch directory. The driver uses a temporary profile and a fresh disposable copy of the released watershed.

```shell
python 06_Competitive_Validation/phase1/reservoir/run_probe.py path/to/hec-ressim-4.1.2-win-x86_64.zip path/to/HEC-ResSim-4.1.2 path/to/scratch
```
