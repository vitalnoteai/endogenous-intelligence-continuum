# 2022 resource use and costs at the two field sites

DC Water reported **$83.179 million** of FY2022 Wastewater Treatment Operations expense and **286 million US gallons/day** treated. Applying that rounded average over 365 days gives **about $0.2105 per m³ treated** for this department. The treatment department operates Blue Plains and manages plant resources including the combined heat and power facility. Separate maintenance, other departments, capital, financing and lifecycle costs would need to be reconciled for a facility-wide comparison. [Operator responsibilities and FY2022 actuals, PDF pp. 15–16](https://www.dcwater.com/sites/default/files/finance/budgets/2024/Approved%20FY%202024_Section%20VII_Departmental%20Summaries.pdf#page=16) · [Fiscal year and treatment volume, PDF pp. 15–16](https://www.dcwater.com/sites/default/files/finance/budgets/2024/Approved%20FY%202024_Section%20II_Budget%20Overview.pdf#page=16)

## D24 · Blue Plains

| Record | Window | Reported or derived result |
|---|---|---:|
| Wastewater Treatment Operations, actual | Oct 2021–Sep 2022 | $83,179,000 |
| Chemicals, included above | Oct 2021–Sep 2022 | $29,858,000 |
| Utilities and rent, included above | Oct 2021–Sep 2022 | $27,693,000 |
| Operator treatment volume derived from 286 MGD | Oct 2021–Sep 2022 | 395.16 million m³ |
| EPA outfall 002 discharge derived from monthly rates | Oct 2021–Sep 2022 | 394.77 million m³ |
| EPA outfall 002 discharge derived from monthly rates | Jan–Dec 2022 | 408.41 million m³ |
| Walt Bailey unit net electrical generation, EIA generation schedule | Jan–Dec 2022 | 58,214 MWh |
| Same unit, gross generation less station use, EIA source and disposition | Jan–Dec 2022 | 57,756 MWh |

The operator reports expense in thousands of nominal dollars. Personnel and the published nonpersonnel subtotal add exactly to the reported department total. The separately rounded numeric components sum to $1,000 more. The calculation uses the reported total, retains two dash entries as missing and excludes the separately listed $38,000 capital-equipment line. The combined utilities-and-rent line cannot isolate electricity expenditure. The operator’s electricity chart ends in September 2022 and lacks numeric bar labels and an explicit energy unit on its left axis. It supplies no verified full-calendar consumption series. [DC Water departmental tables and energy chart, PDF pp. 16 and 21](https://www.dcwater.com/sites/default/files/finance/budgets/2024/Approved%20FY%202024_Section%20VII_Departmental%20Summaries.pdf#page=21)

The EPA reconstruction uses permit DC0021199, outfall 002, monthly flow code 50050/MK, measured continuously. Each qualified daily rate is multiplied by the days in its month. One million US gallons equals 3,785.411784 m³. The FY2022 discharge average, 285.718 MGD, rounds to the operator’s treatment figure. Differences in sampling boundaries and input precision limit that reconciliation. Dividing departmental spending by FY2022 outfall volume instead gives a cross-boundary exposure of about $0.2107/m³. Calendar 2022 flow is reserved for the matching energy window. [Frozen EPA monitoring files and sampling rules](../field_anchors/README.md) · [EPA download register](https://echo.epa.gov/tools/data-downloads/icis-npdes-dmr-and-limit-data-set)

**The federal energy schedules disagree by 458 MWh.** DC Water identifies the Bailey facility at Blue Plains. EIA plant 59012 is the DC Water-operated combined heat and power generator. Its gas and other-biogas rows sum to 58,214 MWh. The separate disposition form reports 69,151 MWh gross, 11,395 MWh station use, 57,756 MWh direct use and zero incoming electricity. The annual disposition balances internally. Gross less station use still falls 458 MWh below the generation schedule. The two figures correspond respectively to 0.14254 and 0.14142 kWh generated per m³ discharged when the generation schedule is used first. Both ratios describe generation relative to the same calendar-year discharge. Total plant power consumption, grid imports, savings and net treatment energy intensity remain unresolved. The solar plant 63917 has another operator and annual reporting frequency. [DC Water facility identification](https://www.dcwater.com/bailey-bioenergy-facility) · [EIA-923 final 2022 archive](https://www.eia.gov/electricity/data/eia923/archive/xls/f923_2022.zip)

## D05 · Hoover Dam at Lake Mead

The Bureau of Reclamation reports conventional hydro generation to EIA in separate Nevada and Arizona rows. The Nevada side recorded 1,628,822 MWh and the Arizona side 1,537,746 MWh in 2022. The combined **3,166,568 MWh** matches the twelve monthly sums exactly. The receipt pairs calendar months with published end-of-month elevations. Hydraulic head, turbine efficiency, release volume and the incumbent’s Nile operating policy cannot be inferred from that pairing. [USBR powerplant description](https://www.usbr.gov/lc/hooverdam/faqs/powerfaq.html) · [EIA annual final data](https://www.eia.gov/electricity/data/eia923/) · [Existing elevation observations](../field_anchors/README.md)

| Boulder Canyon Project rate period | Annual base charge | Composite comparison rate | Energy comparison rate | Capacity comparison rate |
|---|---:|---:|---:|---:|
| FY2022, Oct 2021–Sep 2022, BCP-F10 | $67,355,778 | 20.63 mills/kWh | 10.32 mills/kWh | $2.03/kW-month |
| FY2023, Oct 2022–Sep 2023, BCP-F11 | $66,798,560 | 22.43 mills/kWh | 11.22 mills/kWh | $2.17/kW-month |

The Western Area Power Administration bills the annual base charge in proportion to each contractor’s allocation. It publishes the listed unit rates for comparison. The charge covers projected project revenue requirements with offsets and includes obligations beyond plant operations. The calculation keeps these two fiscal periods separate from calendar-year production. Actual plant expense and realized sales revenue remain unknown. [FY2022 notice, pp. 1–2](https://public-inspection.federalregister.gov/2021-18172.pdf#page=2) · [FY2023 notice, pp. 1 and 9](https://public-inspection.federalregister.gov/2022-20189.pdf#page=9)

## Reproduction and limitations

The [protocol](protocol.json) was committed alone in `0f9d1e5e571aba3affb552b4d5a56fcea704976f` before the new outcome extraction. It discloses the previously seen balances, projections and monitoring panels. The [official source records](official_records.json) preserve URLs, dates, file and workbook hashes, original reported units, PDF locations and the relevant table cells. [Results](results.json) contain the arithmetic and all monthly joins. The published precision of the source figures governs interpretation. Extra decimal places preserve reproducibility.

The EIA workbook for schedules 2–5, first sheet, contains the monthly net generation cells in CB–CM and annual generation in CR. The selected Hoover records are rows 152 and 4320 and the Bailey records are 10424 and 10425. Column R identifies monthly respondents. Electricity source and disposition appear on row 3682 of the schedules 6–7 workbook, first sheet. Source data files may contain agency estimates and allocations. Frequency establishes the reporting schedule. The retained fields do not certify individual meter readings or give cell-level uncertainty bounds. [EIA survey scope and downloads](https://www.eia.gov/electricity/data/eia923/)

Run the default standard-library check from the repository root. The second command additionally retrieves the seven public source documents and re-extracts the tables using Python and `pypdf`. The optional `--source-dir` flag accepts a local cache with the names recorded in the source manifest. The operator’s FY2022 chart label was also checked visually against the rendered PDF.

```powershell
python -B 06_Competitive_Validation/phase_i/field_costs/check.py
python -B 06_Competitive_Validation/phase_i/field_costs/extract.py
```

Seven synthetic controls reject partial, duplicate or invalid flow panels, fiscal/calendar mismatches, a zero denominator, annual-only monthly generation and double counting. The two original sites supply quantitative operating context. A native efficiency or cost comparison still requires reconciled boundaries, workload, quality requirements and resource accounting.
