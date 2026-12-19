---
id: BCSO:0857
label: Catalysis
module: M28
parent: BCSO:0014
constraints: A16, A34, A43, A53
predicates: none
links:
  - BCSOR:121 BCSO:0868 | modulates: a catalyst raises the rate of a reaction in both directions without changing its equilibrium constant
  - BCSOR:018 BCSO:0048 | enzymatic catalysis saturates at a maximal rate Vmax = kcat·[E]total, a transport-like capacity
  - BCSOR:003 BCSO:0734 | enzyme catalysis participates in every metabolic pathway and sets its flux
  - BCSOR:003 BCSO:0589 | drug biotransformation proceeds by enzymatic catalysis (COMT and MAO for noradrenaline, cytochrome P450 for many drugs)
  - BCSOR:009 BCSO:0605 | regulated by: the amount of catalyst, and so Vmax, rises with enzyme induction
  - BCSOR:126 BCSO:0540 | counteracted by: enzyme inhibitors (acetazolamide on carbonic anhydrase, ACE inhibitors on angiotensin-converting enzyme) oppose the catalysis that a diagnosed mechanism depends on
---
# BCSO:0857 Catalysis

## 1. Identity
ID BCSO:0857, label Catalysis, module M28 Physical, Chemical & Information Foundations, release parent BCSO:0014 Process, tier 2.
Release definition (RC-3.0 draft): "A process in which an entity increases the rate of a transformation by lowering its activation barrier without being consumed by the transformation."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A process in which a catalyst participates; it modifies another process (a reaction or transformation). Parent Process fits. The catalyst itself is a material entity bearing a catalytic function; the record keeps the process and the bearer apart. [authoring judgment]

## 3. Scope and distinctions
An instance names the catalyst, the transformation it accelerates, the rate enhancement or kinetic constants (kcat, Km), and the conditions. Carbonic anhydrase hydrating CO2, COMT methylating noradrenaline, cytochrome P450 oxidations, and acid catalysis of ester hydrolysis are instances.
- Reaction BCSO:0868: the transformation itself; catalysis changes its rate, not its stoichiometry or equilibrium.
- Biotransformation BCSO:0589 (Tier 2, M21): drug metabolism, most of which is catalysed; not all biotransformation is enzymatic.
- Modulation BCSO:0525 (Tier 1): change of a function's gain or set-point by a modulator; allosteric regulation of an enzyme modulates catalysis, it is not catalysis.
- Binding BCSO:0519 (Tier 1): the catalyst binds its substrate, but binding without rate enhancement (a receptor, a transporter, an antibody) is not catalysis.
- Signal amplification BCSO:0651 (Tier 2): catalytic cascades amplify, but amplification is the output property.
- Transport BCSO:0741 (Tier 2): carriers are not consumed either, but they move a quantity rather than transform it.

## 4. Necessary conditions
- A transformation that occurs, at some rate, without the catalyst.
- A rate increase in the catalyst's presence.
- The catalyst is regenerated at the end of each cycle (net stoichiometry unchanged).
- The equilibrium constant of the transformation is unchanged; a catalyst cannot drive a reaction against its free energy.

## 5. Required attributes
- `catalyst_ref`, `transformation_ref` (reaction), `kcat` (s⁻¹), `Km` (concentration), `kcat_over_Km` (M⁻¹s⁻¹), `rate_enhancement` (kcat/kuncat) where known, `conditions` (temperature, pH), `inhibitors` and `activators`, `scale` (A53: single enzyme, tissue, whole body), `time` (A02 for induced or inhibited states).

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- modulates (BCSOR:121) BCSO:0868 Reaction: rate up, equilibrium unchanged.
- constrained by (BCSOR:018) BCSO:0048 Capacity: Vmax.
- participates in (BCSOR:003) BCSO:0734 Metabolism.
- participates in (BCSOR:003) BCSO:0589 Biotransformation: COMT, MAO, CYP enzymes.
- regulated by (BCSOR:009) BCSO:0605 Pathway induction: more enzyme, higher Vmax.
- counteracted by (BCSOR:126) BCSO:0540 Inhibitor: acetazolamide, ACE inhibitors.
- Incoming: Biotransformation BCSO:0589 is mediated by Catalysis.

## 7. Domain profile bindings
Not warranted: catalysis is a domain-neutral process; individual enzymes are identified by EC numbers in an enzyme profile, and drugs that inhibit them by drug terminologies, not at this class.

## 8. Physiological exemplar
Carbonic anhydrase catalyses CO2 + H2O ⇌ H2CO3 with a turnover number of the order of 10⁶ per second, so CO2 hydration in red cells keeps pace with capillary transit [S1, high] [S2, high]. Noradrenaline is inactivated by COMT and MAO, which is one reason its plasma half-life is only minutes [S3, moderate]. Angiotensin-converting enzyme catalyses angiotensin I to angiotensin II; in haemorrhage the renin-angiotensin system contributes to vasoconstriction and sodium retention [S2, high]. Michaelis-Menten kinetics describe most single-substrate enzymes: rate v = Vmax[S]/(Km + [S]) [S4, high] [S1, high].

## 9. Failure and pathophysiology
Loss of catalysis: inherited enzyme deficiencies (phenylketonuria from phenylalanine hydroxylase deficiency) accumulate substrate [S1, high]. Saturation: when substrate exceeds Km by far, rate stops rising and elimination becomes zero order (ethanol, phenytoin at high doses) [S5, high]. Temperature and pH outside the operating range reduce activity (hypothermia slows drug metabolism) [S1, high]. Reasoning failure: assuming a catalyst can shift an equilibrium or that more enzyme always means more product when substrate supply limits flux. [authoring judgment]

## 10. Observables and measurement
Initial rate versus substrate concentration (Michaelis-Menten fit for Km and Vmax), turnover number kcat (s⁻¹), specificity constant kcat/Km (M⁻¹s⁻¹), inhibition constants Ki [S1, high]. Clinically, enzyme activity is inferred from substrate and product levels or drug clearance, and genotype or phenotype of drug-metabolizing enzymes [S5, high].

## 11. Temporal behaviour
Each catalytic cycle takes microseconds to seconds (1/kcat). Enzyme amount changes over hours to days by induction or degradation; irreversible inhibitors act until new enzyme is synthesized (aspirin on platelet COX-1 for the platelet's life) [S5, high]. [S1, high]

## 12. Clinical reasoning use
Question: which enzyme sets the rate of this transformation, and is it saturated, induced or inhibited? It explains drug interactions (CYP inhibition raising victim drug levels), non-linear kinetics at high doses, and why a drug can block a pathway's output. Ignoring it leads to linear dose predictions where kinetics are saturable. [authoring judgment]

## 13. Intervention and pharmacological evidence
ACE inhibitors lower angiotensin II formation and are guideline therapy in heart failure with reduced ejection fraction and hypertension [Evidence: guideline] [S6, high]. Acetazolamide inhibits carbonic anhydrase, causing bicarbonate diuresis [Evidence: mechanistic] [S5, high]. Inhibition of drug-metabolizing enzymes raises exposure of drugs they clear (CYP3A4 inhibitors) [Evidence: mechanistic] [S5, high].

## 14. Non-biological realization
Indexes, caches, hardware accelerators and heuristics that speed a computation without being used up; in chemistry, industrial catalysts [authoring judgment]. Mapping kind: identity/reuse for chemical catalysis outside biology; heuristic for software accelerators (they reduce cost, but there is no activation barrier or unchanged equilibrium in the physical sense), TM0.

## 15. Mathematical representation
Arrhenius: k = A·exp(−E_a/RT); transition state theory (Eyring): k = (k_B T/h)·exp(−ΔG‡/RT) [S7, high]. A catalyst lowers ΔG‡ by ΔΔG‡, giving rate enhancement k_cat/k_uncat = exp(ΔΔG‡/RT); at 310 K each 5.9 kJ/mol of barrier lowering raises the rate about tenfold (RT·ln 10) [S7, high] [authoring judgment]. Equilibrium unchanged: K_eq = k_f/k_r, both rates scaled by the same factor [S7, high]. Michaelis-Menten (quasi-steady state for E + S ⇌ ES → E + P): v = k_cat[E]_T[S]/(K_m + [S]), K_m = (k_−1 + k_cat)/k_1 [S4, high] [S1, high]. Competitive inhibition: apparent K_m multiplied by (1 + [I]/K_i); non-competitive: V_max divided by (1 + [I]/K_i) [S1, high].

## 16. Parameters and ranges
- turnover number of carbonic anhydrase | kcat_CA | about 10⁶ | s⁻¹ | [S1, high]
- diffusion-limited upper bound of kcat/Km | kcat_Km_max | about 10⁸ to 10⁹ | M⁻¹·s⁻¹ | [S1, high]
- activation free energy reduction per tenfold rate gain at 310 K | ΔΔG‡_10 | about 5.9 | kJ/mol | [authoring judgment]
- Michaelis-Menten rate law | v_MM | Vmax·[S]/(Km + [S]) | concentration/time | [S4, high]

## 17. Computational realization
A `Catalysis` process `{catalyst_ref, reaction_ref, kcat, Km, Ki_by_inhibitor, conditions, induction_state, time}`. RT07 (reasoning engine) uses saturable rate laws to predict flux and drug clearance, and flags non-linear regimes when substrate approaches Km; RT05 (semantic validator) refuses any model in which a catalyst changes the equilibrium constant or is net-consumed; RT08 (planner) uses inhibitor links (BCSOR:126) to propose enzyme-targeted interventions against a diagnosed mechanism. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Catalysis in its source basis; enzyme inhibition reaches P018 MechanismMatched through the intervention, target and mechanism hypothesis, not through this class.

## 19. Executable check
`check_catalysis(c)` refuses an instance in which the catalyst appears in the net stoichiometry, the equilibrium constant differs with and without catalyst, or Vmax is given without a declared enzyme amount or conditions; it refuses a linear clearance prediction when declared concentrations exceed Km.

## 20. Falsifier
If a putative catalyst were consumed stoichiometrically, or shifted the equilibrium composition of the transformation rather than only its rate, the process would not be catalysis and the record's classification would be wrong.

## 21. Competency questions
- Which enzyme limits the rate of this transformation, and is it saturated?
- Will inhibiting this enzyme reduce the diagnosed mechanism's product, and by how much?
- Does enzyme induction or inhibition explain a change in drug exposure?

## 22. Axiom bindings
- A16 Intervention rationale: an enzyme inhibitor used against a mechanism references the catalysed step it blocks.
- A34 Semantic determinacy: kinetic constants carry units and conditions.
- A43 Unit compatibility: kcat, Km and kcat/Km are not mixed.
- A53 Scale binding: single-enzyme constants are not read as whole-body clearance without aggregation.

## 23. Source register
- S1: Berg JM, Tymoczko JL, Gatto GJ and Stryer L, 2019, Biochemistry, 9th edition, W.H. Freeman; chapters on enzymes (basic concepts and kinetics, catalytic strategies); page to confirm.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; chapters on CO2 transport and the renin-angiotensin system; chapter/page to confirm.
- S3: Levophed (norepinephrine bitartrate) injection, US prescribing information (DailyMed); clinical pharmacology section; wording to confirm against current label.
- S4: Michaelis L and Menten ML, 1913, Die Kinetik der Invertinwirkung, Biochemische Zeitschrift 49:333 to 369; English translation: Johnson KA and Goody RS, 2011, Biochemistry 50(39):8264 to 8269.
- S5: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; chapters on drug metabolism, diuretics and antiplatelet drugs; edition and page to confirm.
- S6: Heidenreich PA, Bozkurt B, Aguilar D et al., 2022, 2022 AHA/ACC/HFSA guideline for the management of heart failure, Circulation 145(18):e895 to e1032.
- S7: Atkins P, de Paula J and Keeler J, 2018, Atkins' Physical Chemistry, 11th edition, Oxford University Press; chapters on reaction kinetics and transition state theory; page to confirm.

## 24. Known gaps and limitations
Release finding: the definition says "lowering its activation barrier"; enzymes also accelerate by substrate positioning and by changing the reaction path (covalent intermediates), which is usually described as a different path with a lower barrier, so the wording holds if "barrier" means the highest barrier on the realized path. Wanted link: Activation barrier BCSO:0871 (Tier 3) and Rate law BCSO:0877 (Tier 3), the natural targets for "lowers" and for Michaelis-Menten; both are out of scope at Tier 2. Wanted relation: "catalysed by / catalyses" between a reaction and the catalyst entity; BCSOR:121 modulates is the nearest fit and loses the "not consumed" semantics.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
