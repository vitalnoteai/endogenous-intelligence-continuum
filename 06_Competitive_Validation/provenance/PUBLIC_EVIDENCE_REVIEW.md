# Public evidence and executed-result review

**Review conclusion:** The register accurately transcribes all 30 rows of the pinned research atlas and appropriately classifies the public figures as comparison context. The accepted grid acceleration and crop summaries reproduce from their raw CSV files using the stated cluster-level calculations. Two material presentation issues were identified and corrected by the integrator during this review: dropped metric qualifiers and an ambiguous IBM attribution denominator. No reviewed evidence establishes that all thirty systems outperform current commercial leaders at peak capacity.

Reviewed 10 December 2026. Public register snapshot SHA-256: `536cc10282e39c0ee12a686767f6be36de01b99da1e721cf960b047959b95032`. Pinned repository commit: `9c0fbe073ce3776a873c9656208eeb924b6a8042`. Atlas SHA-256: `4512a6a53150f339d3c650adbf84fed07850a37e1ea277f1a219d029a4020cda`.

## Review independence and scope

This is a cross-review by a collaborator who did not implement the grid matrix-reuse or crop comparison. I independently recomputed their aggregate statistics and bootstrap intervals from saved CSV data, inspected their frozen protocols and interpreted their declared endpoints. I did not rerun the engines or conduct independent field replication. The arithmetic receipts are saved in PUBLIC_EVIDENCE_REVIEW_CALCULATIONS.json.

I implemented the D03 microgrid adapters/revision and compiled the nine industrial benchmark source records. Any comments here about D03 or those source records are explicitly **self-review**, not independent replication or external scientific certification. Using a separate PyPSA representation checks computational consistency; it does not calibrate the author's underlying burden model to an electrical plant.

## Register accuracy and presentation findings

The register has 30 domain records and 38 public references. Every repository result, comparator/tradeoff and evidence-type field exactly matches the pinned Thirty_Domain_Atlas.csv. The recorded atlas hash matches the file. All 38 references have `same_input_head_to_head_with_user_system=false` and `public_claim_is_peak_sustained_capacity=false`. Every domain marks peak commercial superiority as not established. These classifications should remain visible in rendered outputs, rather than being relegated solely to hidden metadata.

### Corrected: metric qualifiers were lost during normalization

The initial normalized display string omitted qualifiers stored in nested metric records. That converted upper bounds, lower bounds and selected-episode figures into apparently exact generic performance values. The integrator corrected the normalizer, and the updated register was checked again.

The affected examples include PTV's **up to 8%**, Siemens' **up to 30%/15%/30%**, DHI's **greater than 20%, model-predicted**, Nokia's **up to 71%/65%, extrapolated**, Kinaxis' **greater than USD 400,000/250,000**, and the XSOAR **single cited alert episode**. Keep these qualifiers in the public Markdown/CSV/PDF derivatives too. An upper-bound marketing benefit is not a mean, an operating guarantee or a peak-capacity measurement.

### Corrected: IBM's 25% attribution denominator

IBM's Evides case reports 43% lower total cloud cost during the first three months and separately estimates that the solution alone produced a **25% reduction in total cloud spend**. The original register wording could be read as 25% of the 43% saving. The updated conditions now preserve the total-spend denominator. Neither statement measures physical data-center efficiency or unfinished node-hours.

Primary source checked: https://www.ibm.com/case-studies/evides (retrieval `turn304935187view2`).

### Confirmed: Giatec historical first batch versus current averages

The September 2022 launch report attributes **27% lower cement use and 13% overall cost savings** to Angelle Materials' first optimized batch. The current SmartMix page separately describes approximately **10% average material reduction on optimized first-year mixes**, with those opportunities affecting about 20% of the mix portfolio. The first-batch cement measure, optimized-mix material average and overall production portfolio are different denominators. The register correctly keeps the historical customer example separate and does not call 27% the current customer average.

Primary sources checked: https://www.giatecscientific.com/company-news/giatec-launches-smartmix-an-ai-powered-mix-management-software-at-nrmcas-concreteworks-2022/ (`turn304935187view4`) and https://www.giatecscientific.com/products/software/smartmix/ (`turn304935187view3`).

### Confirmed: Tesla configuration and efficiency boundaries

Tesla's ordering page specifies **93.7% round-trip efficiency** for the **979 kW / 3,916 kWh four-hour** configuration with **480 V AC** interconnection. It separately lists 92.0% for the two-hour order configuration. Tesla's Megablock material advertises **up to 91%** for a system including medium-voltage equipment; the manufacturer event description expressly includes auxiliary loads in that medium-voltage figure. The register appropriately distinguishes the products and boundaries.

Do not describe 93.7% as the tested efficiency of every current Megapack/Megablock, silently substitute one boundary for the other, or compare either with a source cell/storage efficiency without matching terminal locations, auxiliary loads, temperature, duration, power, initial/final state of charge and aging state. Product ratings do not themselves establish achieved peak capacity in this user's implementation. The exact deployed build/version remains unverified.

Primary sources checked: https://www.tesla.com/megapack/design (`turn304935187view0`); https://www.tesla.com/megapack (`turn450629665search0`); Tesla's manufacturer presentation https://www.youtube.com/watch?v=wNSS19XKXRE (`turn450629665youtube6`).

## Grid matrix-reuse cross-review

Independent recomputation from `results/grid/paired_dispatches.csv` recovered:

| Check | Recomputed result |
|---|---:|
| Distinct case inputs | 256 |
| Paired timing rows | 768 |
| Seed clusters | 16 |
| Cold full-dispatch CPU | 13.086378203 s |
| Revised full-dispatch CPU | 11.275388361 s |
| CPU reduction | 13.838739901% |
| Seed-cluster bootstrap 95% interval | 10.215796728%–17.351876337% |
| Native model constructions | 2,304 to 768 |
| Recorded physical/LP agreement flags | All passed |

The recomputed interval exactly matches the saved summary using 10,000 draws and seed 889900. The uncertainty unit is the seed cluster, preserving both designs, all scenarios and three timing repeats. It is not 768 independent environmental trials or 2,304 independent scientific experiments. The report's distinction between 256 distinct inputs, 768 paired timings and 16 clusters is appropriate.

The result supports a **local implementation speedup with identical solver results**. The revised code reuses the matrix but discards solver state; identical solution vectors and objective values are recorded. This does not by itself improve the grid design, the physical energy capacity or an external commercial product.

### Peak classification and numerical residuals

The separate ten-case static demand sweep preserves the source's 24-hour storage-energy bound. Both designs fully serve the highest no-shedding demand point tested, **957 GW**. The maximum served quantities at the overloaded 1,276-GW demand point are approximately **973.869 GW** and **974.085 GW**, accompanied by load shedding. They must not be called fully served capacity, a continuous 24-hour delivered-load demonstration or a global maximum certificate. The report already makes this distinction.

One additional numerical qualification: the peak CSV's maximum **post-loss source energy-balance error is 0.001064856 GW, approximately 1.065 MW**. This differs from the independent linear-program constraint residual of approximately 1e-12. The finite approximate loss-update loop explains why LP feasibility and recomputed physical balance are distinct measures. Keep the tiny LP residual labeled as an LP residual. Do not turn it into a claim that the full physical energy balance is exact. This does not change the matched implementation-speed result because both arms preserve the same source output, but it belongs in any physical-model accuracy discussion.

## Crop cross-review

The final CSV contains **120 arm-runs: five arms on 24 paired environments, formed from eight weather years and three soils**. The bootstrap's unit is the weather-year cluster. It is not 120 field trials or 24 independent years. Development used different years with equal 300-run budgets per tuned family. The engine is the official FAO AquaCrop model; the reference policies are declared local control rules, not a commercial GrowSphere execution.

Independent recomputation using the frozen year clusters, 10,000 resamples and seed 128317 reproduced all four comparison intervals. The primary repaired-component versus tuned reference comparison is **−0.017040957 t/ha**, 95% interval **−0.025694979 to −0.008576130**, with the same mean gross irrigation. The new component therefore did not beat the strongest tuned reference under the declared joint success rule. Its small +0.004526408 t/ha difference from the other tuned reference has an interval spanning zero.

The repair's gain versus the original transferred request rule is **+4.817645946 t/ha**, interval **+3.325250870 to +5.933916728**, at the same mean gross irrigation. The mean yield change from 5.8784 to 10.6961 t/ha is a valid engineering-repair result. It is not a win over the strongest reference. The 175 mm figure is **gross irrigation allocation**; net delivered irrigation is lower because delivery efficiency is 0.93. Neither irrigation amount is total crop water use, which also includes rainfall and stored soil water.

Only the irrigation-request component was transferred. Storage networks, pathogen control, nutrients, cost model and autonomous design generation were excluded, as the protocol explicitly declares. The result does not measure the full original agricultural system and is not a maximum-yield or peak-farm-capacity certification.

## D03 self-review and remaining checks

For D03, the newly frozen revision supports lower compute cost at numerically identical outcomes versus its earlier exact solver implementation. Its 24 MW, 72-hour case is a chronological **authored simulation** reaching the common source's conservation ceiling with no terminal reserve draw. All three controllers tie on that physical sustained capacity. At 37.4 MW offered load they fail the full-service criterion, and the revision has an unfavorable runtime comparison. These qualifications are in the report. They preclude an all-conditions or commercial peak-capacity claim.

At review time, the separate battery revision had development artifacts but no completed sealed result summary. It is **pending and not reviewed as a finished benchmark**. Any later battery or expanded peak-check output needs its own completion/integrity review before being added to accepted result counts. No forecast of its eventual outcome is included here.

## Leadership and publication boundary

Several public entries are operational studies, clinical trials, government hardware demonstrations, commissioned estimates or vendor case studies. They are relevant quantitative references; they are not all current ranked commercial products. Product build, population, baseline period or uncertainty is frequently absent, and the register explicitly records those omissions. A vendor-reported analyst Leader category or an archived coding benchmark first-place result has a narrower scope than best current performance across an entire discipline.

The assembled evidence legitimately supports: (1) traceable archival simulation results with their tradeoffs, (2) attributed public competitor/context figures, (3) an executed crop-component repair with a preserved primary comparison loss, (4) a grid implementation speedup with unchanged physical outputs, and (5) the scoped D03 implementation and capacity checks. It does not establish that all 30 systems beat current industry leaders at peak operating capacity. Keeping that boundary is necessary to make the actual engineering accomplishments reviewable and credible.
