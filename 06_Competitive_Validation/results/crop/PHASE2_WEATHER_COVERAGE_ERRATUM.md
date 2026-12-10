# Phase 2 weather-coverage correction

The distributed Tunis rainfall file contains 8,552 daily observations from 1979-01-01 through 2002-05-31. Phase 2 requested a 150-day season beginning 2002-05-01. The unchanged official engine wraps the precipitation index to the beginning of the file at end-of-input; it used 1979 rainfall beginning on the requested date 2002-06-01. This behavior was verified against the saved generated `RainData.SIM`, not inferred only from the header.

The 2002 run is preserved as an actual computational result, but it is not a complete observed 2002 growing-season climate. No original record has been changed. Reanalysis using all seven complete-coverage final years 1995–2001, without reselection or retuning, gives corrected reserve yield 10.646932 t/ha and strongest tuned reference 10.666161 t/ha. Their paired difference is −0.019229 t/ha, with a 95% weather-year cluster interval of −0.028234 to −0.010659. Thus the original strongest-reference loss remains. The repair gain over the directly transferred rule is +5.473363 t/ha, interval +4.854922 to +6.150426.

The archived eight-year values continue to describe their executed input combination. Complete-coverage scientific interpretation should use the seven-year reanalysis. The Phase 3 runner adds a complete daily coverage guard before model execution. The original source, original report and raw outputs remain unchanged; this correction is additive.

Full arithmetic, source hash, coverage dates and the exact copied-rain verification are in `PHASE2_WEATHER_COVERAGE_ERRATUM.json`.

Exact reproduction uses NumPy PCG64/default_rng seed 128317, reset for each comparison, and 10,000 bootstrap replicates. Each paired weather-year difference averages the three soils; seven whole weather-year means are sampled with replacement. The reported 95% intervals use the 2.5th and 97.5th percentiles. Run `python reproduce_phase2_erratum.py` from this package layout to reproduce the JSON values.
