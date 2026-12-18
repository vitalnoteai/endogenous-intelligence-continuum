---
id: BCSO:0324
label: Energy currency
module: M04
parent: BCSO:0046
constraints: A02, A06, A53
predicates: none
links:
  - BCSOR:003 BCSO:0734 | ATP is produced by catabolic and consumed by anabolic and work-performing steps of metabolism
  - BCSOR:009 BCSO:0039 | cellular ATP concentration is held nearly constant by homeostatic regulation of supply against use
  - BCSOR:097 BCSO:0320 | the currency pool is coupled to a phosphocreatine buffer through creatine kinase
  - BCSOR:007 BCSO:0017 | the currency's state is characterized by ATP/ADP ratio, energy charge or phosphorylation potential
  - BCSOR:077 BCSO:0865 | the common exchange rate is the free energy of hydrolysis of the carrier
---
# BCSO:0324 Energy currency

## 1. Identity
ID BCSO:0324, label Energy currency, module M04 Resource, Capacity & Reserve, RC-3.0 parent BCSO:0046 Resource. Tier 2.
Definition (RC-3.0 additions): "A resource carrier that couples energy-yielding to energy-requiring processes by rapid, shared interconversion at a common exchange rate."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A material entity (a carrier molecule pool) bearing a resource role. Parent Resource (BCSO:0046) fits: the carrier is the consumable enabling quantity. [authoring judgment]

## 3. Scope and distinctions
Instances: ATP (with ADP and Pi) in all cells [S1, high]; GTP for protein synthesis and G-protein signalling; the proton-motive force across the inner mitochondrial membrane as an upstream currency [S2, high].
- Resource pool BCSO:0047: any bounded stock; a currency is defined by coupling many producers and consumers at one exchange rate.
- Buffer BCSO:0320: phosphocreatine is an energy buffer, not the currency: few processes use it directly; it regenerates ATP [S4, high].
- Metabolism BCSO:0734: the transformations; the currency is what they exchange.
- Free energy BCSO:0865: the exchange rate; the currency is its carrier.

## 4. Necessary conditions
- Coupling: produced by energy-yielding and consumed by energy-requiring processes.
- Sharing: many processes use the same carrier.
- Rapid interconversion: turnover much faster than the pool size, so the pool is small relative to flux.
- A common exchange rate (free energy per unit carrier). Without sharing it is a dedicated intermediate.

## 5. Required attributes
- `carrier` (ATP, GTP, token budget), `compartment`, `pool_size` with unit and time (A02), `turnover_rate`, `exchange_rate` (free energy per mole), `producers[]`, `consumers[]`, `buffer_ref`, `scale` (A53).

## 6. Connections
- is_a BCSO:0046 Resource (RC-3.0 parent).
- participates in (BCSOR:003) BCSO:0734 Metabolism: produced by catabolism, consumed by synthesis and work.
- regulated by (BCSOR:009) BCSO:0039 Homeostatic regulation: ATP concentration varies little while flux varies widely.
- coupled to (BCSOR:097) BCSO:0320 Buffer: phosphocreatine and creatine kinase.
- has state variable (BCSOR:007) BCSO:0017 State variable: ATP/ADP ratio, energy charge.
- has quantity kind (BCSOR:077) BCSO:0865 Free energy: the exchange rate.

## 7. Domain profile bindings
Not warranted: the class is a functional role; the carrier molecules have ChEBI identifiers but no profile binds the currency role.

## 8. Physiological exemplar
ATP hydrolysis to ADP and Pi has a standard free-energy change of about −30.5 kJ/mol; under cellular conditions the actual free-energy change is larger in magnitude, roughly −50 to −65 kJ/mol [S2, high]. An adult turns over roughly their own body weight of ATP per day while the body pool is small [S3, moderate], so supply must match use continuously. In haemorrhagic shock, falling oxygen delivery limits oxidative ATP production; cells shift to anaerobic glycolysis, producing lactate, and failing ATP-dependent ion pumps lead to cell swelling and injury [S5, high].

## 9. Failure and pathophysiology
Because one currency serves many processes, its depletion fails many functions at once: Na+/K+-ATPase failure, loss of calcium homeostasis, contractile failure and cell death in ischaemia and shock [S5, high]. Reasoning failure: treating each failing function as separate when they share one energetic cause. [authoring judgment]

## 10. Observables and measurement
Tissue ATP and phosphocreatine by 31P magnetic resonance spectroscopy (research); clinically indirect: lactate and lactate/pyruvate ratio as markers of anaerobic metabolism, which also rise for other reasons [S5, moderate].

## 11. Temporal behaviour
Pool turnover in seconds to minutes in active tissue; phosphocreatine buffers ATP during abrupt demand rises for seconds [S4, high]; ischaemic depletion over minutes. [authoring judgment]

## 12. Clinical reasoning use
Question: is a multi-organ failure pattern explained by a common energy supply failure (oxygen delivery, mitochondrial poisoning) rather than separate causes? Ignoring the shared currency fragments one mechanism into many hypotheses. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: no clinical intervention supplies or targets the currency directly; resuscitation restores oxygen delivery and is recorded under those classes.

## 14. Non-biological realization
A unified compute or token budget drawn on by all subprocesses of an agent, or scheduler credits in a cluster: one currency, many producers and consumers, depletion fails many tasks at once. Mapping kind: functional analogy; TM0. [authoring judgment]

## 15. Mathematical representation
Pool balance dA/dt = Σ_k J_prod,k − Σ_j J_use,j with A small relative to fluxes (turnover time τ = A / Σ J_use short). Each coupled process j proceeds only if ΔG_j + n_j·ΔG_ATP < 0, so all consumers share the exchange rate ΔG_ATP.

## 16. Parameters and ranges
- standard free energy of ATP hydrolysis | dG0_ATP | about −30.5 | kJ/mol | [S2, high]
- in-cell free energy of ATP hydrolysis | dGp_ATP | about −50 to −65 | kJ/mol | [S2, moderate]
- daily whole-body ATP turnover, adult | ATP_turn_day | about 1 body weight | kg per day per kg body mass | [S3, moderate]

## 17. Computational realization
A shared `Budget` resource with producers, consumers, balance and exchange rate. RT11 (monitor) tracks balance and turnover; RT08 (planner) charges every action to the shared budget; RT05 (semantic validator) refuses a plan whose consumers are not charged to the declared currency. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Its pool can be a critical resource in P001 Viable (CriticalResourcesAboveFloor) and an input to P005 ReserveAdequate when a profile names it. [authoring judgment]

## 19. Executable check
`currency_balance(pool, producers, consumers, interval)` refuses a balance without time index or unit, refuses a consumer not charged to the pool, and flags (refuses to report as normal) a negative projected balance.

## 20. Falsifier
If depletion of the putative currency in a system failed only one process and left the other declared consumers unaffected, the carrier would not be a shared currency in that system.

## 21. Competency questions
- Which processes share this energy carrier, and is supply meeting combined use?
- Does a multi-function failure trace to one depleted currency?

## 22. Axiom bindings
- A02 State-time binding: pool size and balance are time-indexed.
- A06 Reserve contextuality: the buffer and pool are reserves only relative to demand and time horizon.
- A53 Scale binding: cellular currency claims do not project to whole-body energy balance without aggregation.

## 23. Source register
- S1: Alberts B et al., 2014, Molecular Biology of the Cell, 6th edition, Garland Science; energy conversion, ATP as activated carrier (chapter/page to confirm).
- S2: Nelson DL and Cox MM, 2017, Lehninger Principles of Biochemistry, 7th edition, W.H. Freeman; bioenergetics, phosphoryl group transfers and ATP (chapter/page to confirm).
- S3: Törnroth-Horsefield S and Neutze R, 2008, Opening and closing the metabolite gate, PNAS 105(50):19565 to 19566.
- S4: Wallimann T et al., 1992, Intracellular compartmentation, structure and function of creatine kinase isoenzymes in tissues with high and fluctuating energy demands: the phosphocreatine circuit for cellular energy homeostasis, Biochemical Journal 281:21 to 40.
- S5: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; circulatory shock, cellular deterioration (chapter/page to confirm).

## 24. Known gaps and limitations
The exchange rate is not constant: in-cell ΔG of ATP hydrolysis varies with ATP/ADP/Pi ratios, so "common exchange rate" holds within a compartment at a time, not universally. The ATP turnover figure is a widely quoted estimate, graded moderate. Lactate as a marker of currency failure is confounded (adrenergic glycolysis, reduced clearance).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
