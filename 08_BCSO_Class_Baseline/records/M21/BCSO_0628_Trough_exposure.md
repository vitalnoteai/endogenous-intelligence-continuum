---
id: BCSO:0628
label: Trough exposure
module: M21
parent: BCSO:0580
constraints: A02, A43, A45
predicates: none
links:
  - BCSOR:103 BCSO:0579 | is about: Cmin summarizes the lowest point of the exposure profile in a dosing interval
  - BCSOR:101 BCSO:0618 | derived from: valid only for a sample drawn immediately before the next dose at or near steady state
  - BCSOR:101 BCSO:0599 | derived from: obtained by exposure monitoring
  - BCSOR:025 BCSO:0401 | contributes to: trough-guided dose adjustment changes dose or interval to hold the trough in range
---
# BCSO:0628 Trough exposure

## 1. Identity
ID BCSO:0628, label Trough exposure, module M21 Pharmacokinetics & Exposure, parent BCSO:0580 Exposure metric (RC-3.0 Tier 3 addition).
Definition: "Exposure metric equal to the concentration immediately before the next administration at or near steady state."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A quantity value summarizing an exposure profile. Parent Exposure metric fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one trough level for one agent, regimen and patient at steady state.
- Peak exposure BCSO:0621: the maximum.
- A random level: not a trough unless drawn just before the next dose.
- Exposure target BCSO:0581: a trough range is one form of target.
- Continuous infusion: no trough; the steady-state level is used. [authoring judgment]

## 4. Necessary conditions
- Repeated intermittent dosing.
- A sample drawn immediately before the next dose (declared tolerance).
- At or near steady state.

## 5. Required attributes
- `agent_ref`, `value`, `unit`, `sampling_time_ref`, `regimen_ref`, `steady_state_flag`, `assay`.

## 6. Connections
- is_a BCSO:0580 Exposure metric (parent).
- is about (BCSOR:103) BCSO:0579 Exposure.
- derived from (BCSOR:101) BCSO:0618 Dose-relative sampling time and (BCSOR:101) BCSO:0599 Exposure monitoring.
- contributes to (BCSOR:025) BCSO:0401 Dose adjustment.

## 7. Domain profile bindings
In a CDISC SDTM PP profile, trough concentration maps to the PK parameter test code CTROUGH [S3, moderate].

## 8. Physiological exemplar
Vancomycin: trough targets of 15 to 20 mg/L were used for serious MRSA infections; the 2020 guideline moved to AUC-guided dosing (AUC 400 to 600 mg·h/L) because trough-only dosing raised nephrotoxicity without clear benefit [S1, high]. The trough is still the most common TDM target for many agents [S2, high].

## 9. Failure and pathophysiology
A level drawn after the dose or before steady state is misread as a trough. A trough in range can coexist with an excessive AUC, so trough-only control can overexpose [S1, high].

## 10. Observables and measurement
Single timed sample before a dose, assay in mg/L or micromol/L [S2, high].

## 11. Temporal behaviour
Meaningful after about 4 to 5 half-lives on a stable regimen; rises with accumulation and falls with augmented clearance [S2, high].

## 12. Clinical reasoning use
Question: is exposure adequate across the whole interval? Ignoring it misses sub-therapeutic coverage late in the interval or accumulation in renal failure. [authoring judgment]

## 13. Intervention and pharmacological evidence
Vancomycin dosing has shifted from trough-only to AUC-guided monitoring [Evidence: guideline] [S1, high].

## 14. Non-biological realization
Minimum residual influence before the next reinforcement: the lowest cache warmth or buffer level just before refill. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
C_trough,ss = C(tau) at steady state; for a one-compartment IV bolus regimen, C_trough,ss = (Dose/V)·exp(−k·tau)/(1 − exp(−k·tau)). [S2, high]

## 16. Parameters and ranges
- vancomycin historical trough target for serious MRSA infection | C_trough_vanco | 15 to 20 | mg/L | [S1, high]
- vancomycin AUC24 target (MIC 1 mg/L) | AUC_target_vanco | 400 to 600 | mg·h/L | [S1, high]
- steady-state trough, one-compartment IV bolus | C_trough_ss | (Dose/V)·exp(−k·tau)/(1 − exp(−k·tau)) | mg/L | [S2, high]

## 17. Computational realization
An `ExposureMetric(kind=trough){value, unit, sampling_time_ref, regimen_ref}`. RT05 refuses classification as trough unless the sampling time is within the pre-dose window and steady state is flagged (A02, A45). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Trough results feed P017 ReassessmentRequired (was exposure adequate?) for intermittently dosed agents. [authoring judgment]

## 19. Executable check
`is_trough(sample)` returns true only for a pre-dose sample at steady state within the declared window. It refuses post-dose samples, refuses samples before steady state, and refuses comparison with a target in other units.

## 20. Falsifier
If trough levels predicted efficacy and toxicity no better than random-time levels for an agent with large peak-trough fluctuation, the trough's privileged role for that agent would be wrong.

## 21. Competency questions
- Is this level a valid trough?
- Is the trough in the target range, and does it reflect adequate interval coverage?

## 22. Axiom bindings
- A02 State-time binding: trough is tied to its pre-dose time and steady state.
- A43 Unit compatibility: compared with targets in matching units.
- A45 Reference contextuality: regimen and assay are named.

## 23. Source register
- S1: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S3: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).

## 24. Known gaps and limitations
The definition says "at or near steady state" without a criterion; the record uses 4 to 5 half-lives. For continuous infusions (noradrenaline, esmolol) the class does not apply. The CDISC code CTROUGH is recalled, not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
