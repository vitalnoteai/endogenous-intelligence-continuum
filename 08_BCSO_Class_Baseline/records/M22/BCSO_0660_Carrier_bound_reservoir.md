---
id: BCSO:0660
label: Carrier-bound reservoir
module: M22
parent: BCSO:0047
constraints: A01, A02, A03, A42, A45
predicates: none
links:
  - BCSOR:120 BCSO:0637 | bound by: the pool exists because the messenger is reversibly bound by its carrier
  - BCSOR:064 BCSO:0320 | the reservoir corresponds to the buffer element in the control account of the same system
  - BCSOR:117 BCSO:0611 | quality of: the unbound fraction is the complementary quality of this pool
  - BCSOR:017 BCSO:0579 | dissociation from the carrier sustains free messenger and therefore exposure at the target
  - BCSOR:077 BCSO:0240 | a bound pool is reported as a concentration or a percentage and must declare which
  - BCSOR:102 BCSO:0097 | indicated by: the pool is indicated by paired total and free measurement records
---
# BCSO:0660 Carrier-bound reservoir

## 1. Identity
ID BCSO:0660, label Carrier-bound reservoir, module M22 Signalling & Neuromodulation, parent BCSO:0047 Resource pool (RC-3.0 draft addition, Tier 3).
Definition: "Resource pool of messenger reversibly bound to carrier molecules, inactive while bound, which buffers fluctuations and prolongs signal half-life."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A material entity treated as a resource pool: the aggregate of messenger molecules held in reversible complex with carrier proteins in a declared compartment. Parent Resource pool BCSO:0047 fits, because the class is the stored quantity, not the binding process (BCSO:0519) and not the carrier protein itself. [authoring judgment]

## 3. Scope and distinctions
An instance is a named messenger bound to a named carrier in a named compartment at a time: cortisol bound to corticosteroid-binding globulin and albumin in plasma, thyroxine bound to thyroxine-binding globulin, transthyretin and albumin, calcium bound to albumin, a drug bound to alpha-1-acid glycoprotein.
- Unbound fraction BCSO:0611 (M21): the ratio of free to total, a quality of the same system; this class is the bound pool itself.
- Buffer BCSO:0320: the general damping element; a carrier-bound reservoir is one realization, restricted to reversible carriage of a messenger.
- Binding BCSO:0519: the process that fills and empties the pool. Test: is the entity a quantity held, or an interaction event?
- Volume of distribution BCSO:0583: a kinetic parameter summarizing distribution including tissue binding, not a compartment-specific pool.
- Reserve capacity BCSO:0050: a reserve is defined against a demand (A06); a carrier-bound reservoir is mobilized by mass action, not by a controller.

## 4. Necessary conditions
- A messenger and a declared carrier with reversible binding. Covalent or irreversible sequestration is not this class.
- Inactivity while bound: the bound form does not engage the receptor. Remove this and the pool is not a reservoir but a second active species.
- Rapid equilibrium with the free pool, so that the bound pool buffers free concentration.
- A declared compartment (A01) and time index (A02).

## 5. Required attributes
- `messenger_ref`, `carrier_ref`, `compartment_ref`, `time` (A02).
- `total_concentration`, `free_concentration`, `bound_fraction` with quantity kind and unit (A42).
- `carrier_concentration` and `affinity` (K_d), `assay` and `reference_interval` context (A45).

## 6. Connections
- is_a BCSO:0047 Resource pool (parent).
- bound by (BCSOR:120) BCSO:0637 Signalling messenger: the pool exists because the messenger is bound by its carrier.
- buffers / is realized as a buffer (BCSOR:064) BCSO:0320 Buffer: the reservoir maps to the buffer element in the control account of the same system.
- quality of (BCSOR:117) BCSO:0611 Unbound fraction: the unbound fraction is the complementary quality of this pool in the same compartment.
- replenishes (BCSOR:017) BCSO:0579 Exposure: dissociation from the carrier sustains free messenger and therefore exposure at the target.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: a bound pool is reported as a concentration or a percentage and must declare which.
- indicated by (BCSOR:102) BCSO:0097 Measurement record: the pool is read from a pair of records (total and free), never from a total alone.

## 7. Domain profile bindings
Total and free hormone measurements have distinct LOINC codes (total cortisol, free cortisol, total thyroxine, free thyroxine), and a clinical profile must bind the analyte code that matches which pool is being asserted; reusing those codes rather than minting BCSO children satisfies A27 [S5, high].

## 8. Physiological exemplar
Roughly 90 percent of circulating cortisol is bound to corticosteroid-binding globulin and albumin, leaving about 10 percent free and able to enter cells and bind the glucocorticoid receptor [S1, high]. Thyroxine is more than 99.9 percent protein-bound, with a free fraction of the order of 0.02 to 0.03 percent, which is one reason its half-life is about a week while that of the less tightly bound triiodothyronine is about a day [S1, high] [S2, moderate]. The free hormone hypothesis states that the free concentration, not the total, determines the biological effect at the receiver [S3, moderate].

## 9. Failure and pathophysiology
Two failure modes matter. First, carrier change without signal change: pregnancy and oestrogen raise binding globulins and nephrotic syndrome and critical illness lower them, so total levels move while free levels are near normal [S1, high] [S2, moderate]. In critical illness, corticosteroid-binding globulin and albumin fall and measured total cortisol can appear normal or low while free cortisol is high, so adrenal insufficiency is overdiagnosed from total cortisol in hypoproteinaemic patients [S4, moderate]. Second, loss of buffering: when the reservoir is small, the free concentration tracks secretion directly and swings with each pulse.

## 10. Observables and measurement
Total concentration by immunoassay or mass spectrometry; free concentration by equilibrium dialysis or ultrafiltration, or estimated from total plus carrier concentration; bound pool reported as total minus free or as a percentage bound [S1, high] [S4, moderate]. Equilibrium dialysis is the reference method for free cortisol and is not routinely available, so clinical practice mostly infers the free pool [S4, moderate]. A total result and a free result are different observables about the same system and must not be substituted for one another (A03) [authoring judgment].

## 11. Temporal behaviour
Association and dissociation at the carrier are fast, reaching equilibrium in seconds, so the pool is in quasi-equilibrium with the free concentration at physiological time scales [S3, moderate]. The buffering effect appears on the time scale of secretory pulses (minutes to hours) and of elimination: a large bound pool lengthens apparent half-life, about 7 days for thyroxine against about 1 day for triiodothyronine [S1, high]. Carrier protein concentrations change over days to weeks, so a shifted total with an unchanged free level is a subacute pattern [S2, moderate].

## 12. Clinical reasoning use
Question: does a high or low total messenger level mean a high or low signal at the receiver, or only a changed carrier? The error from ignoring the class is treating a carrier artefact as endocrine disease, for example diagnosing hypothyroidism from a low total thyroxine in nephrotic syndrome or adrenal insufficiency from a low total cortisol in a hypoalbuminaemic shocked patient [S1, high] [S4, moderate]. In the shock exemplar, this is the measurement-side counterpart of a receiver-side permissive deficit: both present as "the hormone looks wrong", and only the free pool distinguishes them [authoring judgment].

## 13. Intervention and pharmacological evidence
- In critically ill patients with low serum albumin, total cortisol underestimates free cortisol, so cortisol-based diagnosis of adrenal insufficiency in that setting should use free cortisol or be interpreted with the binding state in mind [Evidence: observational] [S4, moderate].
- Thyroid hormone replacement is titrated to thyrotropin and free thyroxine rather than total thyroxine, precisely because carrier changes move the total [Evidence: guideline] [S2, moderate].
- Protein binding also governs drug reservoirs: displacement interactions are usually clinically minor because the freed drug is simultaneously cleared, so a binding-displacement claim must show a change in unbound exposure, not only in total concentration [Evidence: mechanistic] [S6, high].

## 14. Non-biological realization
A buffered cache or token bucket in front of a consumer: items are held inactive in the cache, released by demand, and the cache both smooths bursts in the producer's rate and lengthens the time the resource remains available after production stops [authoring judgment]. Mapping kind: functional; TM0. The mapping holds for buffering and for apparent lifetime; it does not carry the measurement trap, because an engineered cache usually exposes free and held counts separately, whereas assays report the sum.

## 15. Mathematical representation
With a single class of carrier sites, mass action gives B = B_max·[F] / (K_d + [F]) and T = F + B, where F is free, B bound and T total messenger. The buffering strength is dT/dF = 1 + B_max·K_d/(K_d + F)^2, the factor by which a change in total is attenuated in the free pool. The unbound fraction is fu = F/T. With elimination acting only on the free pool, the apparent elimination rate is k_app = k_free·fu, so a larger bound fraction lengthens apparent half-life.

## 16. Parameters and ranges
- free fraction of plasma cortisol | fu_cortisol | about 10 | percent | [S1, high]
- free fraction of plasma thyroxine | fu_T4 | about 0.02 to 0.03 | percent | [S1, high]
- elimination half-life of thyroxine (large bound reservoir) | t_half_T4 | about 7 | day | [S1, high]
- elimination half-life of triiodothyronine (smaller bound reservoir) | t_half_T3 | about 1 | day | [S1, high]
- buffering factor of a one-site carrier pool | beta_buf | 1 + B_max·K_d/(K_d + F)^2 | dimensionless | [authoring judgment]
- plasma albumin below which total cortisol understates free cortisol in critical illness | alb_threshold | below 25 | g/L | [S4, moderate]

## 17. Computational realization
A `CarrierBoundPool` record `{messenger, carrier, compartment, total, free, bound_fraction, K_d, carrier_conc, time, assay}` with a derived free-from-total estimator. RT03 resolves analyte codes and refuses to unify a total-analyte code with a free-analyte code; RT04 refuses a concentration without a unit (A42); RT05 refuses an inference from a total level to a receiver-level signal claim when carrier state is abnormal or unknown; RT11 flags trends in total that are not matched by free measurements. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class in its source basis. The pool supplies evidence for P006 EvidenceSufficient: a total-messenger result is not sufficient evidence for a free-signal claim when the carrier state is unknown, so the profile must require the free measurement or declare the assumption. It also bears on P010 ApparentRecovery, since a normalized total level can mask an abnormal free level.

## 19. Executable check
`validate_carrier_pool(p)` checks that messenger, carrier, compartment, time and units are declared, and that free is not greater than total. It refuses an instance where free exceeds total, refuses a bound_fraction given without the analyte pair it was computed from, and refuses a claim of the form "receiver signal is low" supported only by a total-messenger measurement when carrier concentration is abnormal or absent; it returns UNKNOWN when only the total is available and carrier state is not declared.

## 20. Falsifier
If, in a patient whose binding globulin concentration had halved, the free messenger concentration halved with the total while secretion was unchanged, the class's buffering claim would be wrong. Likewise, if a messenger with a 99 percent bound fraction showed the same apparent elimination half-life as its unbound analogue with equal intrinsic clearance, the reservoir would not be prolonging the signal.

## 21. Competency questions
- Does this abnormal total level reflect a changed signal or a changed carrier?
- How much does the bound pool attenuate a pulse in secretion at the receiver?
- Which measurement must be ordered before acting on this hormone result?

## 22. Axiom bindings
- A01 Contextualized identity: the pool is declared with messenger, carrier and compartment.
- A02 State-time binding: bound and free quantities are state values indexed to a time.
- A03 Observation-state separation: a total assay result is an observation of two pools summed, not the state of the active signal.
- A42 Measurement determinacy: concentrations and fractions carry quantity kind, value and unit.
- A45 Reference contextuality: reference intervals for total analytes depend on carrier state (pregnancy, oestrogen, hypoproteinaemia) and must declare it.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; thyroid and adrenocortical hormone chapters; edition and page to confirm.
- S2: Melmed S et al. (eds), 2020, Williams Textbook of Endocrinology, 14th edition, Elsevier; thyroid hormone transport and binding proteins; edition and page to confirm.
- S3: Mendel CM, 1989, The free hormone hypothesis: a physiologically based mathematical model, Endocrine Reviews 10(3):232 to 274.
- S4: Hamrahian AH, Oseni TS and Arafah BM, 2004, Measurements of serum free cortisol in critically ill patients, New England Journal of Medicine 350(16):1629 to 1638.
- S5: Regenstrief Institute, LOINC, distinct codes for total and free cortisol and for total and free thyroxine, https://loinc.org.
- S6: Brunton LL, Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacokinetics and drug interactions chapters; edition and page to confirm.

## 24. Known gaps and limitations
The definition says "inactive while bound", which is true for the classical free hormone account but not universally: megalin-mediated uptake of carrier-hormone complexes and transthyretin transport into cerebrospinal fluid are routes by which bound hormone reaches receivers, so the definition should read "not directly available to the receptor" rather than inactive. The parent Resource pool BCSO:0047 is apt for the quantity but carries a mobilization-by-controller reading that does not apply: this pool is mobilized by mass action alone. Release finding: BCSOR:117 has quality was used in the "quality of" reading to reach Unbound fraction BCSO:0611, which is the inverse direction of the natural reading (the pool has the quality), and M21's BCSO:0611 names this class as a wanted link, so the lead should decide which record carries the link. A relation "buffers / buffered by" would be more honest than BCSOR:064 maps to for the Buffer link, which is used here as a within-biology functional correspondence rather than a cross-domain mapping.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
