---
id: BCSO:0863
label: Entropy
module: M28
parent: BCSO:0240
constraints: A28, A31, A34, A43
predicates: none
links:
  - BCSOR:103 BCSO:0368 | is about: Shannon entropy is a functional of a probability distribution, H(X) = −Σ p log p
  - BCSOR:103 BCSO:0016 | is about: thermodynamic entropy is a property of a macrostate of a physical system
  - BCSOR:101 BCSO:0866 | derivation of: mutual information is computed from entropies, I(X;Y) = H(X) − H(X|Y)
  - BCSOR:101 BCSO:0214 | derivation of: translation loss can be quantified as the conditional entropy H(X|Y) of source meaning given the translated form
  - BCSOR:066 BCSO:0213 | has boundary condition: Shannon and thermodynamic entropy coincide (up to k_B ln 2 per bit) only when the distribution is over the physical microstates of the system
  - BCSOR:079 BCSO:0242 | entropy carries a unit: J/K (thermodynamic) or bit or nat (information)
---
# BCSO:0863 Entropy

## 1. Identity
ID BCSO:0863, label Entropy, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0240 Quantity kind, tier 2.
Release definition (RC-3.0 draft): "A measure of the number of microstates compatible with a macrostate (thermodynamic) or the expected surprisal of a probability distribution (Shannon); related via Gibbs entropy."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A quantity kind with two readings that share one formula. Thermodynamic entropy is a state function of a physical system (J/K). Shannon entropy is a functional of a probability distribution over any set of outcomes (bits). Parent Quantity kind fits both; the record requires every instance to declare which reading it uses (field 5). [authoring judgment]

## 3. Scope and distinctions
An instance names the reading (thermodynamic, Gibbs, Shannon, differential), the system or random variable, the distribution or macrostate, the base or unit, and the value. The entropy change of melting ice, the Shannon entropy of a differential diagnosis distribution, and the entropy rate of a symbol source are instances.
Where the two readings coincide: Gibbs entropy S = −k_B Σ p_i ln p_i over the microstates of a physical system is Shannon entropy of that distribution multiplied by k_B ln 2 per bit; for an isolated system at equilibrium with W equiprobable microstates both reduce to S = k_B ln W (Boltzmann) [S1, high] [S2, high]. Jaynes showed that equilibrium statistical mechanics follows from maximizing Shannon entropy subject to known constraints [S3, high]. Landauer's principle ties them physically: erasing one bit of information held in a physical memory dissipates at least k_B T ln 2 of heat [S4, high] [S5, high].
Where they do not coincide:
- Shannon entropy over non-physical outcomes (diagnoses, words, codes) has no thermodynamic meaning; lowering the entropy of a clinician's differential by a test does not lower any physical entropy.
- The second law (entropy of an isolated system does not decrease) is a physical law; there is no such law for a belief distribution, which can lose entropy when evidence arrives.
- Thermodynamic entropy is defined (as a state function) at or near equilibrium; Shannon entropy is defined for any distribution.
- Differential entropy of continuous variables can be negative and depends on the coordinate system; thermodynamic entropy cannot be negative in the third-law convention.
- "Approximate entropy" and "sample entropy" of heart rate variability are regularity statistics (negative log conditional probabilities of pattern matches), neither thermodynamic entropy nor the Shannon entropy of a declared distribution [S6, high].
Confusable classes:
- Mutual information BCSO:0866: a difference of entropies; measures dependence, not uncertainty.
- Information gain BCSO:0131: reduction in entropy of a belief after evidence; a change, not a level.
- Uncertainty BCSO:0104: an information artifact recording that something is not known; entropy is one measure of it for a distribution.
- Noise BCSO:0107: a quality of a signal; high-entropy noise is unpredictable, but entropy is not noise.
- Free energy BCSO:0865: G = H − TS uses thermodynamic entropy only.

## 4. Necessary conditions
- A declared reading: thermodynamic (macrostate and physical system) or information-theoretic (random variable and distribution).
- For Shannon entropy, a normalized probability distribution and a logarithm base.
- For thermodynamic entropy, a physical system, a macrostate and a reference state.

## 5. Required attributes
- `reading` (thermodynamic, Gibbs, Boltzmann, Shannon, differential, entropy rate), `system_ref` or `variable_ref`, `distribution_ref` or `macrostate`, `unit` (J/K, bit, nat; A43), `log_base`, `value`, `estimator` (plug-in, bias-corrected) and sample size for estimates, `conditions` (temperature for thermodynamic), `conversion` (k_B ln 2 per bit if a mapping between readings is claimed).

## 6. Connections
- is_a BCSO:0240 Quantity kind (release parent).
- is about (BCSOR:103) BCSO:0368 Probability distribution: Shannon reading.
- is about (BCSOR:103) BCSO:0016 System state: thermodynamic reading, a macrostate.
- derivation of (BCSOR:101) BCSO:0866 Mutual information.
- derivation of (BCSOR:101) BCSO:0214 Translation loss: conditional entropy as a loss measure.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the readings coincide only over physical microstates.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- Related, not linked: Information gain BCSO:0131 is the expected entropy reduction (linked from Mutual information).

## 7. Domain profile bindings
Not warranted: entropy is a domain-neutral quantity kind; heart rate variability entropy indices are device-specific statistics and would be coded in a monitoring profile, not as this class.

## 8. Physiological exemplar
Information reading: a differential diagnosis of two equally likely causes of shock (haemorrhage versus sepsis) has entropy 1 bit; four equally likely causes, 2 bits; a test that resolves it completely gains that many bits [S2, high] [authoring judgment]. Thermodynamic reading: living cells maintain low internal entropy by exporting entropy as heat and waste, which requires continuous free energy input; at 37 °C the Landauer bound per erased bit is about 3.0 × 10⁻²¹ J, many orders of magnitude below the energy cost of a neural spike [S4, high] [S7, moderate]. Heart rate variability: reduced sample entropy of heart rate has been reported in neonatal sepsis before clinical signs; this is a regularity statistic, not thermodynamic entropy [S6, low].

## 9. Failure and pathophysiology
Reasoning failures dominate: equating loss of physiological "complexity" with thermodynamic entropy; treating a low-entropy (overconfident) belief as accurate; comparing entropies in bits with entropies in nats; computing plug-in entropy from small samples (biased low) [S2, high] [authoring judgment]. In physiology, failure of free energy supply (ischaemia) lets gradients dissipate, an increase in thermodynamic entropy of the cell that tracks loss of function [S8, moderate].

## 10. Observables and measurement
Thermodynamic: from heat capacity and calorimetry, ΔS = ∫ dq_rev/T (J/K) [S1, high]. Shannon: computed from a known or estimated distribution; estimators are biased with small samples [S2, high]. HRV approximate and sample entropy: computed with declared template length m and tolerance r from RR interval series [S6, high].

## 11. Temporal behaviour
Thermodynamic entropy of an isolated system does not decrease; open systems (organisms) can keep internal entropy steady by exporting entropy [S1, high]. Information entropy of a belief rises with time as evidence ages and falls when evidence arrives; there is no monotone law. [authoring judgment]

## 12. Clinical reasoning use
Question: how uncertain is this distribution, and how much could a test reduce it? Entropy quantifies the spread of a differential and supports choosing the most informative next test. The second reading explains the energy cost of maintaining order (gradients, structure). Ignoring the distinction leads to category errors (calling a regular heart rhythm "low entropy" in a thermodynamic sense). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: entropy is a measure, not a mechanism; no drug acts on entropy as such, and interventions that restore gradients act through free energy supply recorded at Free energy BCSO:0865.

## 14. Non-biological realization
Predictive uncertainty of a classifier, entropy regularization in reinforcement learning, compression bounds (no lossless code averages fewer than H bits per symbol) and Landauer limits on erasure in hardware [S2, high] [S5, high]. Mapping kind: identity/reuse for Shannon entropy (the same mathematical object in biology and machines); for thermodynamic claims about computation, identity/reuse through Landauer's principle; any mapping from information entropy to thermodynamic entropy outside physical microstates is heuristic, TM0.

## 15. Mathematical representation
Shannon: H(X) = −Σ_x p(x) log2 p(x) bits; conditional H(X|Y) = −Σ p(x,y) log2 p(x|y); joint H(X,Y) = H(X) + H(Y|X) [S9, high] [S2, high]. Maximum H = log2 n for n equiprobable outcomes. Source coding theorem: expected code length L ≥ H(X) [S9, high]. Differential: h(X) = −∫ f(x) log f(x) dx (can be negative) [S2, high]. Boltzmann: S = k_B ln W; Gibbs: S = −k_B Σ_i p_i ln p_i; so S_Gibbs = (k_B ln 2) · H_bits when p_i is over microstates [S1, high] [S3, high]. Clausius: dS = δq_rev/T; second law dS_isolated ≥ 0 [S1, high]. Landauer: Q_erase ≥ k_B T ln 2 per bit [S4, high]. Sample entropy: SampEn(m, r) = −ln(A/B), A and B counts of template matches of length m+1 and m within tolerance r [S6, high].

## 16. Parameters and ranges
- Boltzmann constant (exact, SI 2019) | k_B | 1.380649 × 10⁻²³ | J/K | [S1, high]
- thermodynamic entropy per bit | k_B ln 2 | about 9.57 × 10⁻²⁴ | J/K | [authoring judgment]
- Landauer minimum heat per erased bit at 310 K | Q_L,310 | about 2.97 × 10⁻²¹ | J | [authoring judgment]
- entropy of a binary variable with p = 0.1 | H_0.1 | about 0.469 | bit | [authoring judgment]
- maximum entropy of n equiprobable outcomes | H_max | log2 n | bit | [S9, high]

## 17. Computational realization
An `Entropy` quantity `{reading, variable_ref or system_ref, distribution_ref, unit, log_base, value, estimator, n_samples}`. RT04 (type and unit checker) refuses arithmetic between bits, nats and J/K without explicit conversion and refuses conversion from bits to J/K unless the distribution is declared over physical microstates; RT07 (reasoning engine) computes expected entropy reduction to rank diagnostic tests; RT05 (semantic validator) refuses labelling an HRV regularity index as thermodynamic entropy (A28). [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Entropy in its source basis; entropy-based information measures inform test choice upstream of P006 EvidenceSufficient but are not its arguments.

## 19. Executable check
`check_entropy(e)` refuses an instance with no declared reading, a distribution that does not sum to 1, a unit inconsistent with the reading, or a mapping between Shannon and thermodynamic entropy without a microstate distribution and the k_B ln 2 conversion.

## 20. Falsifier
If erasing a bit in a physical memory at temperature T were shown to dissipate reliably less than k_B T ln 2 of heat, the record's physical bridge between the readings (Landauer) would be wrong; for the information reading, a uniquely decodable code averaging fewer than H bits per symbol would falsify the coding bound used here.

## 21. Competency questions
- How many bits of uncertainty remain in this differential, and which test reduces them most?
- Is this "entropy" a thermodynamic quantity, a Shannon entropy, or a regularity statistic?
- What is the minimum energy cost of erasing information in this device?

## 22. Axiom bindings
- A28 Typed mapping: any identification of Shannon with thermodynamic entropy declares its mapping kind and scope.
- A31 Boundary-condition obligation: the condition under which the readings coincide is stated.
- A34 Semantic determinacy: reading, base and units are declared.
- A43 Unit compatibility: bits, nats and J/K are not mixed.

## 23. Source register
- S1: Atkins P, de Paula J and Keeler J, 2018, Atkins' Physical Chemistry, 11th edition, Oxford University Press; chapters on the second and third laws and statistical thermodynamics; page to confirm.
- S2: Cover TM and Thomas JA, 2006, Elements of Information Theory, 2nd edition, Wiley-Interscience; chapters 2 (entropy), 5 (data compression) and 8 (differential entropy); page to confirm.
- S3: Jaynes ET, 1957, Information theory and statistical mechanics, Physical Review 106(4):620 to 630.
- S4: Landauer R, 1961, Irreversibility and heat generation in the computing process, IBM Journal of Research and Development 5(3):183 to 191.
- S5: Bérut A, Arakelyan A, Petrosyan A, Ciliberto S, Dillenschneider R and Lutz E, 2012, Experimental verification of Landauer's principle linking information and thermodynamics, Nature 483(7388):187 to 189.
- S6: Richman JS and Moorman JR, 2000, Physiological time-series analysis using approximate entropy and sample entropy, American Journal of Physiology Heart and Circulatory Physiology 278(6):H2039 to H2049.
- S7: Attwell D and Laughlin SB, 2001, An energy budget for signaling in the grey matter of the brain, Journal of Cerebral Blood Flow and Metabolism 21(10):1133 to 1145.
- S8: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on membrane transport and circulatory shock; chapter/page to confirm.
- S9: Shannon CE, 1948, A mathematical theory of communication, Bell System Technical Journal 27:379 to 423 and 623 to 656.

## 24. Known gaps and limitations
Release finding: the definition joins two quantity kinds with different units under one class; "related via Gibbs entropy" is correct but the relation holds only for distributions over physical microstates. A profile should either split the class (thermodynamic entropy, information entropy) or require a reading attribute, as this record does. The why_needed note names Translation loss BCSO:0214 and Information gain BCSO:0131 as based on entropy; both are information-reading uses only. The neonatal HRV example (field 8) rests on Richman and Moorman's methods paper and the HeRO literature; the specific predictive claim should be checked against primary sepsis studies before use. Wanted link: Dissipation BCSO:0875 (Tier 3) for entropy production; Thermodynamic equilibrium BCSO:0880 (Tier 3).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
