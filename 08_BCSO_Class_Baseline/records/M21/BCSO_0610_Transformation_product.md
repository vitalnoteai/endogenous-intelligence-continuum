---
id: BCSO:0610
label: Transformation product
module: M21
parent: BCSO:0003
constraints: A12, A39, A53, A45
predicates: none
links:
  - BCSOR:124 BCSO:0574 | formed from: a transformation product is formed from the administered agent that is its parent
  - BCSOR:003 BCSO:0589 | the product participates in biotransformation as its output, and may itself be a substrate for further steps
  - BCSOR:003 BCSO:0598 | the product participates in excretion, which is usually how it leaves the system
  - BCSOR:025 BCSO:0597 | contributes to: formation of inactive, excretable products contributes to elimination of the parent
  - BCSOR:027 BCSO:0016 | moderated by: the product's own exposure is moderated by system state, since impaired excretion retains polar products
---
# BCSO:0610 Transformation product

## 1. Identity
ID BCSO:0610, label Transformation product, module M21 Pharmacokinetics & Exposure, release parent BCSO:0003 Component (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "Entity produced from an administered agent by biotransformation."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A material entity: a chemical species present in the system because the system made it from something that was given. Parent Component (BCSO:0003) fits in the weak sense that the product is a constituent present in the system; it is not a structural part of the system in the way the parent class's other children are. [authoring judgment]

## 3. Scope and distinctions
An instance is one chemical species formed from one parent agent in one system: normetanephrine and vanillylmandelic acid from noradrenaline; the acid metabolite of esmolol; morphine-6-glucuronide from morphine.
- Active metabolite BCSO:0586: the child class, for products with activity at the system's targets. The distinction is a measured property of the product, not of the reaction.
- Administered agent BCSO:0574: the parent species, which bears the administered-agent role; a product is not administered, which is why it does not inherit that role even when the same molecule can be given directly (morphine is a product of codeine and an agent in its own right, and the two instances are distinct).
- Biotransformation BCSO:0589: the process that forms it; the product is its output.
- Excretion BCSO:0598: the usual exit, often faster for a product than for its parent because conjugation raises polarity.
- Endogenous ligand BCSO:0522 and signalling messengers: a product that happens to be identical to an endogenous species (normetanephrine) is still a transformation product when traced to an administered dose, and the provenance, not the chemistry, separates them.
- A degradation product formed in the container before administration is not in scope: the definition requires the system to have produced it.

## 4. Necessary conditions
- A parent administered agent, identified.
- Formation by the system's own chemical or enzymatic action, not by the formulation or the environment.
- Chemical or structural difference from the parent; an unchanged molecule that has merely moved compartment is not a product.

## 5. Required attributes
- `parent_agent_ref`, `pathway_ref`, `formation_site`, `fraction_formed`, `activity_status` (inactive, active, toxic, unknown), `own_kinetic_parameters` (clearance, volume, half-life), `elimination_route`, `further_products[]`, `time`.

## 6. Connections
- is_a BCSO:0003 Component (parent).
- formed from (BCSOR:124) BCSO:0574 Administered agent: the parent species it came from.
- participates in (BCSOR:003) BCSO:0589 Biotransformation: as the output, and sometimes as the substrate of a further step.
- participates in (BCSOR:003) BCSO:0598 Excretion: the route by which it leaves.
- contributes to (BCSOR:025) BCSO:0597 Elimination: forming an inactive, excretable product is how metabolism eliminates the parent.
- moderated by (BCSOR:027) BCSO:0016 System state: impaired renal function retains polar products.
- Incoming: BCSO:0586 Active metabolite is a kind of transformation product; BCSO:0589 Biotransformation causes it; BCSO:0608 Prodrug is transformed into it.
- Wanted: BCSO:0598 is in scope, but a relation naming the product's own disposition parameters is not available (field 24).

## 7. Domain profile bindings
Laboratory terminologies code specific metabolite measurements (urinary normetanephrine and vanillylmandelic acid are routine assays, each with their own codes), so a laboratory profile binds individual products but not this general class [S1, moderate].

## 8. Physiological exemplar
Noradrenaline is methylated by COMT and deaminated by MAO, and its main products, normetanephrine and vanillylmandelic acid, are inactive at adrenoceptors and are excreted in urine, where they are measured as markers of catecholamine turnover [S1, high] [S2, moderate]. Esmolol illustrates a product with its own, quite different kinetics: red-cell esterases hydrolyse it to an acid metabolite that is essentially inactive but is cleared renally and has a much longer half-life than the parent, so it accumulates in renal impairment while the parent's ultrashort action is unchanged [S3, moderate]. Morphine-6-glucuronide shows the consequential case: a polar product with activity whose renal clearance makes it accumulate in renal failure [S4, moderate].

## 9. Failure and pathophysiology
Products fail the patient in two ways. The product is retained: polar products depend on renal excretion, so acute kidney injury raises their exposure even while the parent's clearance looks normal, and if the product has activity or toxicity the harm appears with no change in the parent's concentration [S4, moderate] [S5, high]. The product is never formed: with an impaired pathway the parent accumulates instead, and for a prodrug the effect is missing [S5, high]. The reasoning failure is to monitor only the parent. A measured parent concentration in the target range says nothing about a product with a longer half-life and a different elimination route [authoring judgment].

## 10. Observables and measurement
Measured as product concentrations in plasma or urine, and summarised as the metabolite-to-parent ratio, which indexes pathway function; urinary recovery over a declared interval gives the fraction of dose appearing as that product [S5, high]. Assays must distinguish the product from an identical endogenous species, which for catecholamine metabolites means interpreting against a baseline rather than against zero (A45) [S1, moderate].

## 11. Temporal behaviour
A product's time course is its own: appearance follows formation, so its peak lags the parent's, and its decline follows its own half-life, which may be far longer than the parent's. Where elimination of the product is slower than its formation, the product becomes formation-rate limited and its apparent half-life is the parent's; where formation is fast and elimination slow, the product accumulates on repeated dosing after the parent has reached steady state [S5, high].

## 12. Clinical reasoning use
Question: what did the body make from this drug, is it active, and can this patient get rid of it? Ignoring products produces unexplained prolonged effects, toxicity in renal impairment, and misread therapeutic drug monitoring, because the measured parent is only part of what is present. [authoring judgment] The same question answers a diagnostic one: in the shared exemplar, urinary catecholamine metabolites are measured precisely because the products persist longer than the parent amines and therefore integrate their release [S1, moderate].

## 13. Intervention and pharmacological evidence
Dose reduction or avoidance of agents with renally cleared active or toxic products in renal impairment follows labels and the clinical pharmacology literature [Evidence: guideline] [S4, moderate] [S5, high]. Monitoring metabolite-to-parent ratios to detect altered pathway function is established practice in therapeutic drug monitoring [Evidence: observational] [S5, moderate]. Measurement of urinary catecholamine metabolites for diagnosis rests on their formation and excretion routes [Evidence: mechanistic] [S1, moderate].

## 14. Non-biological realization
A derived artefact generated from an input and retained after the input is gone: a cached embedding, a compiled rule set, a thumbnail, a log line extracted from a request. It has its own lifetime, its own eviction route and often outlives the thing it came from, and the operational mistake is the same as the clinical one: clearing the original without clearing what was derived from it. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
For a product M formed from parent P: dA_M/dt = fm·f_conv·CL_P·C_P/V_P - CL_M·C_M/V_M, giving at steady state AUC_M/AUC_P = fm·f_conv·CL_P/CL_M. The product's apparent half-life is the larger of its own (ln2·V_M/CL_M) and the parent's, so a product cannot decline faster than it is being formed (formation-rate limitation). Accumulation on repeated dosing follows the product's own accumulation ratio, 1/(1 - e^(-k_M·tau)), which can exceed the parent's substantially.

## 16. Parameters and ranges
- esmolol acid metabolite elimination half-life, against the parent's minutes | t_half_esmolol_acid | about 3.7 | h | [S3, moderate]
- fraction of parent dose appearing as product | f_conv | agent- and pathway-specific, 0 to 1 | dimensionless | [S5, high]
- product-to-parent exposure ratio at steady state | AUC_ratio_M | fm x f_conv x CL_P/CL_M | dimensionless | [S5, high]
- noradrenaline total metabolic clearance, the rate at which products are formed | CL_NE | 3.1 | L/min | [S2, high]

## 17. Computational realization
A `TransformationProduct{parent_ref, pathway_ref, activity_status, kinetic_parameters, elimination_route}` held as a species in its own right in the disposition model, not as an attribute of the parent. RT05 (semantic validator) refuses a product with activity_status unknown in a regimen for a patient with the matching organ impairment (A12), and refuses a washout or monitoring plan derived from the parent's half-life when a product's is longer; RT07 (reasoning engine) simulates parent and products together; RT11 (audit and provenance) keeps the parent link so that a measured species identical to an endogenous one can be attributed (A45). [authoring judgment]

## 18. Predicate roles
No release predicate names this class. Products are the part of the exposure picture that P017 ReassessmentRequired most often misses, since a prolonged or unexpected effect with an in-range parent concentration is a product finding, not a mechanism finding. [authoring judgment]

## 19. Executable check
`register_product(parent, product)` and `simulate(parent, products)`. The validator refuses a product with no declared parent agent or forming pathway, refuses fractions formed that sum above 1 across the declared products of one parent, refuses a product declared with activity but no kinetic parameters of its own, refuses to compute a washout from the parent's half-life when a declared product has a longer one, and refuses to treat a species identical to an endogenous compound as a product without a declared baseline.

## 20. Falsifier
If, after a dose of noradrenaline, no increase in normetanephrine or vanillylmandelic acid excretion were detectable above baseline in a patient with intact renal function and intact COMT and MAO, the assignment of those species as transformation products of the parent would be wrong, and field 8's exemplar would fail.

## 21. Competency questions
- What does the system form from this agent, in what fraction, and by which pathway?
- Does any product have activity or toxicity, and what clears it?
- Whose half-life governs the duration of effect and the washout, the parent's or a product's?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a product whose activity is unknown is recorded as unknown rather than assumed inactive.
- A39 Model-error allowance: product kinetics measured in health are out of distribution in renal and hepatic impairment, which is where products matter most.
- A53 Scale binding: the molecular identity of a product and its whole-body disposition are different scales, and activity at a receptor does not follow from plasma presence.
- A45 Reference contextuality: a product concentration identical to an endogenous species is interpreted against a declared baseline and assay.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3, with routine urinary normetanephrine and vanillylmandelic acid assays as the laboratory counterpart (code set to confirm).
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier; adrenergic transmitter removal and metabolite excretion (chapter and page to confirm).
- S3: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S4: Osborne R, Joel S, Trew D and Slevin M, 1990, Morphine and metabolite behavior after different routes of morphine administration: demonstration of the importance of the active metabolite morphine-6-glucuronide, Clinical Pharmacology and Therapeutics 47(1):12 to 19.
- S5: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: the parent Component (BCSO:0003) is a poor fit. A transformation product is a material species transiently present in a system, not a constituent that participates in system structure or function, which is what that definition says; a chemical-entity or material-entity parent in M28 would be closer, and the release should consider one. Release finding: the definition says "by biotransformation", which excludes products of non-enzymatic chemical change in vivo (spontaneous hydrolysis at body pH), although the sibling definition of Biotransformation BCSO:0589 does include chemical conversion; the two should be aligned. Release finding: there is no relation from a product to its own kinetic parameters, nor from a product to the pathway that formed it (only to the process, via BCSOR:003 participates in), so the forming enzyme and the product's own clearance live in field 5 attributes alone; Biotransformation BCSO:0589 records the mirror image of this gap. The same molecule can be both an administered agent and a transformation product, and the release has no way to say that two instances are the same chemical species in different roles. The esmolol acid metabolite half-life is cited at label level with the revision to confirm.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
