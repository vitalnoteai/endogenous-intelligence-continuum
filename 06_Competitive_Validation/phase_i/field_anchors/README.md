# Field operating limits and observations in 2022

For Blue Plains outfall 002, each of the twelve reported monthly averages for total suspended solids (TSS) was below the applicable 6.1 mg/L limit. For Lake Mead, the forecast used to set the 2022 shortage tier fell inside the applicable 1,050–1,075 ft interval. Both are historical operating records. The two existing native simulations lack the site and observation conditions required to score against them.

| 2022 month end | Blue Plains monthly TSS (mg/L) | Blue Plains monthly discharge (US MGD) | Lake Mead observed month-end elevation (ft) |
|---|---:|---:|---:|
| Jan 31 | 1.13 | 295 | 1067.09 |
| Feb 28 | 1.21 | 286 | 1066.78 |
| Mar 31 | 1.05 | 284 | 1061.49 |
| Apr 30 | 0.76 | 299 | 1054.69 |
| May 31 | 1.09 | 313 | 1047.69 |
| Jun 30 | 0.78 | 293 | 1043.02 |
| Jul 31 | 0.82 | 322 | 1040.92 |
| Aug 31 | 0.98 | 307 | 1044.28 |
| Sep 30 | 0.86 | 281 | 1045.03 |
| Oct 31 | 0.72 | 281 | 1046.28 |
| Nov 30 | 0.79 | 273 | 1043.02 |
| Dec 31 | 0.89 | 311 | 1044.82 |

## D24 · Blue Plains Advanced Wastewater Treatment Plant

The registered selection specifies the major municipal works of the US federal capital, complete-treatment outfall 002 on permit DC0021199, and the last complete calendar year within the listed August 2018 to August 2023 term. The signed permit gives TSS a monthly concentration limit of 6.1 mg/L and requires a daily 24-hour composite sample. It gives separate mass limits of 19,603 lb/day monthly and 29,404 lb/day weekly. Weekly TSS concentration carries a reporting requirement. The table lists monthly and weekly measured flow as monitoring-only, with separate requirements for treatment of specified influent flows. The permit uses 384 MGD as the full-treatment design basis. [Signed permit, Part I, pp. 5 and 9–11](https://www.epa.gov/sites/default/files/2018-08/documents/blueplains_2018_final_permit.pdf#page=9) · [EPA permit register](https://www.epa.gov/npdes-permits/district-columbia-npdes-permits)

The 12 primary DMRs join to a single active, all-months schedule in each fiscal extract by limit value ID 3606389251. The checker also tests permit, version, feature, limit set, location, effective dates, units, averaging code MK, sample type 24, frequency 01/01 and upper-bound qualifier. Every selected TSS value has an exact-value qualifier, a blank no-data code and a blank violation code. The closest reported monthly value to the limit was February at 1.21 mg/L, a difference of 4.89 mg/L. This comparison concerns the reported monthly concentration only. The public extracts contain monthly summaries; individual daily samples and laboratory uncertainty are unavailable here. [EPA state/fiscal-year downloads](https://echo.epa.gov/tools/data-downloads/icis-npdes-dmr-and-limit-data-set) · [EPA data dictionary](https://echo.epa.gov/tools/data-downloads/icis-npdes-dmr-summary) · [EPA statistical codes, p. 79](https://echo.epa.gov/system/files/Effluent%20Exceedance%20Violations_April%202024-508.pdf#page=79)

Across the two fiscal extracts, the selection retained all 120 outfall records for the specified parameters. These comprise 48 TSS records, 24 flow records and 48 carbonaceous five-day biochemical oxygen demand (CBOD5) records. The selection found zero conventional BOD5 records (00310). Carbonaceous BOD5 (80082) has its own laboratory endpoint. In March, April, July and November, the monthly CBOD5 concentration fields contain numbers and blank reported units. This occurs across 16 CBOD5 records counting concentration/mass and monthly/weekly statistics. Original limits, standardized fields and raw numbers remain recoverable from the two ZIPs. No unit was inferred and no missing number was replaced by zero. [EPA records and definitions](https://echo.epa.gov/tools/data-downloads/icis-npdes-dmr-summary)

The monthly discharge series represents 1,033,417.417032 to 1,218,902.594448 m³/day using the exact conversion of US MGD to m³/day. In the authenticated native D24 reference and reduced-blower runs, the two-day summaries both give 50,051.305465 m³/day treated throughput and 7.8 mg/L TSS. The kernel computes a treated-volume-weighted mean of hourly modeled concentrations. The facility reports monthly averages of daily discharges from a specific outfall, sampled as daily 24-hour composites. The independently callable `complete_daily_tss` accepts a full calendar of validated site-equivalent daily composites, rejects duplicate/censored/missing days, and computes their arithmetic mean. Its stricter full-calendar engineering requirement preserves missing-sample uncertainty. The federal definition averages measured daily discharges. Neither the facility DMR reporting basis nor a calibrated site process state can be reconstructed from the two-day fixture. A field result for either native arm remains unknown. [2022 published federal definition](https://www.govinfo.gov/content/pkg/CFR-2022-title40-vol24/xml/CFR-2022-title40-vol24-sec122-2.xml) · [Native D24 observation](../models/observations/D24.json)

## D05 · Lake Mead at Hoover Dam

The Bureau of Reclamation's 2022 annual plan records the August 2021 24-Month Study's projected January 1, 2022 elevation of 1,065.85 ft. The 2007 Interim Guidelines, §2.D.1.a, include both 1,050 and 1,075 ft in this band. The annual plan identifies a shortage condition under that section and the 2019 Lower Basin Drought Contingency Plan, sections III.B.1.a and III.B.2.a. The decision governs calendar 2022. The checker uses the dated official forecast and treats the published annual operating decision as the independent recorded outcome. Other operating tiers, allocation calculations and subsequent years fall outside this check. [USBR annual plan, pp. 27 and 37](https://www.usbr.gov/lc/region/g4000/aop/AOP22.pdf#page=27) · [USBR Interim Guidelines, PDF p. 39](https://www.usbr.gov/lc/region/g4000/4200Rpts/DecreeRpt/2023/1.pdf#page=39)

Every observed month-end has its own date, original feet and converted metres in the receipt. July's 1,040.92 ft illustrates the timestamp issue: inserting a month-end observation into the forecast decision produces an unknown result even when a monthly reading happens to lie inside the band. The native D05 plant receives annual historical Nile volumes and models storage and service in units of 10⁸ m³. The sources do not establish a common reservoir, site-specific elevation–storage relation, datum, release obligations, inflows or matched operating policy. The 2022 field data can check an elevation output for the historical Lake Mead site when those prerequisites are met. [USBR historical observations](https://www.usbr.gov/lc/region/g4000/hourly/mead-elv.html) · [Native D05 observation](../models/observations/D05.json)

## Replay and interpretation

Run from the repository root with standard-library Python. Default mode verifies the pinned data hashes, reconstructs the receipt, exercises 26 controls and compares the decoded JSON exactly. Online mode additionally rehashes the signed permit, the 2022 federal definitions, the annual plan and the guidelines at their source URLs.

```powershell
python -B 06_Competitive_Validation/phase_i/field_anchors/assess.py
python -B 06_Competitive_Validation/phase_i/field_anchors/assess.py --check-online-documents
```

The two original EPA state/fiscal-year ZIPs and a losslessly compressed copy of the original USBR HTML table are retained in this directory. [The machine-readable receipt](observations.json.gz) includes all extracted candidate IDs, original qualifiers, numeric values, units, dates, flags, exclusion reasons, schedules matched, conversion results and native receipt hashes. It also includes the official document digests and page references. All raw columns are recoverable using the stored state extracts. The four official documents are pinned separately by final URL, SHA-256, size, revision header and retrieval time. The decisions and thresholds in the PDFs were transcribed and checked against their identified pages. [Document provenance](official_documents.json)

The selection commits were `67cff9a5cd45f8c123ec849f1be0d3835fedac2f` for D24 and `56996cb31162f644997a6297f46b18c22dc13688` for D05. The TSS ceiling is a protected facility endpoint. The reservoir interval is a categorical operating-rule input. Competitive materiality for a proposed gain, comparator ranking, sustainable capacity, cost and matched site calibration remain open in both domains. [D24 preregistration](protocol.json) · [D05 preregistration](reservoir_selection.json)
