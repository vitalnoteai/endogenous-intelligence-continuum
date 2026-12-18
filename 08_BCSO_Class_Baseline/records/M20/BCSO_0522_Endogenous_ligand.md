---
id: BCSO:0522
label: Endogenous ligand
module: M20
parent: BCSO:0523
constraints: A01, A02, A07, A45
predicates: none
links:
  - BCSOR:120 BCSO:0635 | binds: an endogenous ligand acts at the receptor its system expresses for it
  - BCSOR:110 BCSO:0637 | role of: signalling messengers bear this role when they act by binding a receptor
  - BCSOR:003 BCSO:0638 | an endogenous ligand participates in the signalling process it carries
  - BCSOR:003 BCSO:0065 | endogenous catecholamines participate in baroreflex compensation
  - BCSOR:043 BCSO:0517 | an endogenous ligand interacts with an administered agonist competing for the same sites
---
# BCSO:0522 Endogenous ligand

## 1. Identity
ID BCSO:0522, label Endogenous ligand, module M20 Pharmacodynamics & Modulation, frozen parent BCSO:0523 Ligand.
Frozen definition: "A ligand produced by the focal system itself that acts on its own targets to coordinate function, such as a hormone, transmitter or autacoid."
Development record. RC-3.0 is a draft release; the frozen RC-2.2 core controls where the two meet.

## 2. Ontological category
A role: Ligand plus endogenous origin relative to a declared focal system. The system reference is doing real work, since a molecule endogenous to a patient may be exogenous to a cell preparation and vice versa. Parent Ligand BCSO:0523 fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a molecule the focal system makes and that binds its own targets: noradrenaline from sympathetic terminals, adrenaline from the adrenal medulla, angiotensin II, vasopressin, histamine, adenosine.
- Administered agent BCSO:0574: the same molecule given from outside bears that role instead, with its own exposure profile, and the two co-occupy the same receptors.
- Signalling messenger BCSO:0637: the general information-carrying role, including messengers that are not ligands (heat, stretch, membrane voltage). This class is the intersection of messenger and ligand.
- Agonist BCSO:0517 and Antagonist BCSO:0518: classification by efficacy. Most endogenous ligands are agonists at their own receptors, but endogenous antagonists and inverse agonists exist, so the classes cross-cut rather than nest.
- Modulator BCSO:0526: many endogenous ligands modulate rather than drive, which is why the module's Modulation genus is separate.
- Autacoid, hormone and transmitter: the definition's examples, distinguished by range and route of delivery rather than by anything this class asserts.

## 4. Necessary conditions
- Production by the declared focal system. Remove it and the entity is exogenous (A01).
- Binding at a target of the same system, inherited from Ligand BCSO:0523.
- A coordinating function: the ligand carries a signal between parts of the system. A metabolic by-product that happens to bind a receptor is a ligand but, absent a signalling role, not an endogenous ligand in this sense.

## 5. Required attributes
- `entity_ref`, `source_component` (which cell, tissue or gland produces it), `focal_system_ref`, `targets[]` with affinities, `basal_concentration` and `stimulated_concentration` with units and time index (A02), `release_trigger`, `clearance_route`, `range` (synaptic, paracrine, endocrine).

## 6. Connections
- is_a BCSO:0523 Ligand (frozen parent).
- binds (BCSOR:120) BCSO:0635 Receptor: the receptor the system expresses for this messenger.
- role of (BCSOR:110) BCSO:0637 Signalling messenger: a messenger bears the endogenous-ligand role when its mode of recognition is binding.
- participates in (BCSOR:003) BCSO:0638 Signalling process: it is the carried quantity of emitter-messenger-receiver signalling.
- participates in (BCSOR:003) BCSO:0065 Compensation: endogenous catecholamines, angiotensin II and vasopressin are the carriers of baroreflex and neurohumoral compensation in haemorrhage.
- interacts with (BCSOR:043) BCSO:0517 Agonist: an infused agonist competes at the same sites, so the pharmacological effect of a dose depends on the endogenous concentration at the time.
- Incoming: Modulator BCSO:0526 overlaps for modulatory transmitters; Pharmacological target BCSO:0529 is defined partly by which endogenous ligand recognises it.

## 7. Domain profile bindings
Not warranted: endogenous substances are coded as substances and as laboratory analytes, not as the origin-plus-binding role, so a substance code would assert the molecule and lose the claim that the focal system makes it. [authoring judgment]

## 8. Physiological exemplar
Haemorrhage of 15 to 30 percent of blood volume. Baroreceptor unloading increases sympathetic outflow, and noradrenaline released at vascular and cardiac sympathetic terminals, with adrenaline from the adrenal medulla, acts at alpha-1 and beta-1 adrenoceptors to raise resistance and heart rate; angiotensin II and vasopressin follow over minutes to hours [S1, high] [S2, high]. Plasma catecholamine concentrations rise severalfold in haemorrhagic and septic shock, so the receptors an infused vasopressor must act at are already substantially driven before the infusion starts [S3, moderate]. This is why the pharmacological reasoning must include the endogenous ligand: the infusion is an addition to a loaded system, not a stimulus to a resting one.

## 9. Failure and pathophysiology
Endogenous ligand signalling fails by depletion (sustained sympathetic activation can outstrip catecholamine synthesis and storage), by receptor desensitization and downregulation under continuous high concentrations, and by target-side failure in acidosis and hypoxia [S1, high] [S4, moderate]. Excess is also pathological: sustained catecholamine and angiotensin signalling is the mechanism by which compensation accrues a cost, with splanchnic and renal ischaemia and myocardial oxygen demand, which is adaptive burden BCSO:0069 and the reason compensation does not entail recovery (A07) [S2, high]. The commonest reasoning failure is to compute a drug's expected effect on an empty-receptor assumption when the endogenous ligand already occupies a large fraction of sites.

## 10. Observables and measurement
Plasma or urinary concentrations of catecholamines, angiotensin II, renin activity, copeptin as a vasopressin surrogate; units pmol/L or nmol/L, procedures by immunoassay or mass spectrometry [S3, moderate]. Limits: sampling perturbs the measurement (venepuncture itself raises catecholamines), plasma concentration is a poor proxy for synaptic concentration, and assay availability at the bedside is effectively nil, so clinical practice reads the endogenous ligand indirectly through its effects (vasoconstriction, tachycardia, oliguria) [S1, high] [authoring judgment].

## 11. Temporal behaviour
Time scales are set by release and clearance, not by binding: synaptic noradrenaline acts within milliseconds and is cleared by reuptake in seconds; circulating catecholamines have plasma half-lives of about 2 to 3 minutes; angiotensin II acts over minutes; vasopressin and aldosterone-mediated effects over minutes to hours; erythropoietin-driven responses over days [S1, high] [S5, moderate]. A record asserting a concentration must therefore carry its time index (A02).

## 12. Clinical reasoning use
Question: what is the system already doing to itself, and what does adding a drug change? The class converts a drug question into a signal question: an infused vasopressor supplements a near-maximal endogenous vasoconstrictor drive, a beta-blocker subtracts from an endogenous chronotropic drive, and an antagonist's visible effect is proportional to how hard the endogenous ligand was pushing. Ignoring the class produces both the empty-receptor error above and the misreading of withdrawal phenomena as new disease [S1, high] [authoring judgment].

## 13. Intervention and pharmacological evidence
Replacement reasoning rests on this class: vasopressin is added in septic shock partly on the argument of relative vasopressin deficiency, and guidelines recommend adding it to noradrenaline rather than escalating noradrenaline alone [Evidence: guideline] [S6, high]. Corticosteroid administration in refractory septic shock is likewise argued from insufficiency of an endogenous signal, with a guideline suggestion rather than a strong recommendation [Evidence: guideline] [S6, high]. Mechanistically, the competition between endogenous and administered ligand at a shared site is the reason antagonist effect size scales with endogenous drive [Evidence: mechanistic] [S4, high].

## 14. Non-biological realization
Internally generated broadcast signals that the system both produces and consumes: a reward-prediction-error signal, a global arousal or temperature variable, or a learned confidence estimate that gates downstream processing. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Concentration at the site obeys a balance relation d[E]/dt = R(t) - k_clear[E], with R(t) the release rate set by the controller. With an administered ligand A present, competitive occupancy at a shared site is f_occ,E = ([E]/K_E)/(1 + [E]/K_E + [A]/K_A), so the fractional occupancy attributable to the drug depends on the endogenous concentration, and the apparent potency of A is shifted by the factor (1 + [E]/K_E) [S7, high]. In control terms the endogenous ligand is the actuating signal u(t) of the regulatory loop, and a drug is either an addition to u or a change in the gain that maps u to response [S2, high].

## 16. Parameters and ranges
- endogenous ligand concentration at the site | [E] | basal to stimulated range is analyte-specific; plasma catecholamines rise severalfold in shock | nmol/L | [S3, moderate]
- endogenous ligand dissociation constant at the shared site | K_E | per messenger-receptor pair | mol/L | [S7, high]
- apparent potency shift of an administered competitor from endogenous occupancy | shift | 1 + [E]/K_E | dimensionless | [S7, high]
- circulating catecholamine plasma half-life | t_half_cat | about 2 to 3 | min | [S5, moderate]
- blood loss at which neurohumoral compensation is typically fully engaged | L_comp | 15 to 30 | percent of blood volume | [S2, high]

## 17. Computational realization
An `EndogenousLigand` record `{entity_ref, source_component, focal_system_ref, targets[], concentration_series, release_trigger, clearance_route}`, maintained in the same occupancy block as administered ligands so that competition is computed over all ligands at a site rather than for the drug alone. RT05 (semantic validator) refuses an occupancy computation that omits a declared endogenous ligand at the same site, and refuses a concentration with no time index (A02); RT06 (event-sourced state store) keeps the endogenous series alongside the exposure series; RT11 (monitor) reads a falling response at constant drug exposure and rising endogenous drive as a desensitization or ceiling event rather than as under-dosing; RT07 uses the release term as the control signal of the regulatory loop. [authoring judgment]

## 18. Predicate roles
No frozen predicate names this class. Endogenous ligands carry the CompensationActive term that P002 Compensated requires, and the frozen note on P003 StrainedCompensation that control effort be assessed on profile-named channels applies directly: catecholamine-mediated vasoconstriction and chronotropy are separate channels and must not be collapsed into heart rate alone [S8, high].

## 19. Executable check
`endogenous_context(site, t)` returns the endogenous ligands at a site with their concentrations and provenance. It refuses to return zero for a ligand that was never measured, returning UNKNOWN instead; refuses to compute a drug's occupancy at a site while a declared endogenous competitor's concentration is UNKNOWN unless the profile authorises a stated assumption; and refuses to treat a plasma concentration as a synaptic concentration without a declared conversion model.

## 20. Falsifier
If blocking the system's own production of the named ligand (surgical, genetic or pharmacological) left the coordinated function it is said to carry unchanged, the coordinating claim is wrong for that system. For the shock exemplar specifically: if ganglionic blockade in an experimental haemorrhage model did not reduce the vasoconstrictor and chronotropic response, endogenous catecholamines are not carrying that compensation.

## 21. Competency questions
- What is the system's own drive at this target now, and how much of the receptor population does it already occupy?
- Is this intervention replacing a deficient endogenous signal, adding to a saturated one, or blocking one that is doing useful work?
- Which compensation channels are carried by which endogenous ligands, and are they all still available?

## 22. Axiom bindings
- A01 Contextualized identity: endogeneity is relative to a declared focal system and boundary.
- A02 State-time binding: ligand concentrations are time-indexed; an untimed concentration is incomplete.
- A07 Compensation distinction: endogenous ligand drive can hold output in range while the deficit persists, and does not entail recovery.
- A45 Reference contextuality: basal and stimulated concentration ranges name the population, assay and sampling conditions.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on chemical transmission, adrenergic transmission and the renin-angiotensin system (chapter and page to confirm).
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8; circulatory shock and nervous regulation of the circulation (chapter and page not verified).
- S3: Landry DW and Oliver JA, 2001, The pathogenesis of vasodilatory shock, New England Journal of Medicine 345(8):588 to 595; cited for raised endogenous catecholamine drive and relative vasopressin deficiency in vasodilatory shock, page range not independently verified.
- S4: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; neurotransmission and adrenergic chapters (edition and page to confirm).
- S5: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; clinical pharmacology section (label version and revision date to confirm).
- S6: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S7: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S8: BCSO-UBSRL RC-2.2 frozen release, UBSRL_predicates_v2.2.csv, P002 and P003.

## 24. Known gaps and limitations
Release finding: the class name says "endogenous" but the definition fixes it to "the focal system itself", which is the right reading and makes the role context-dependent; profiles must declare the focal system or the role is undecidable, and the definition does not say so. The relation to Signalling messenger BCSO:0637 in M22 is an overlap rather than a hierarchy: a messenger that acts by binding is an endogenous ligand, one that acts physically is not, and neither class is a subclass of the other, which the release leaves implicit. Numeric endogenous concentrations are not asserted here beyond direction and rough magnitude, because assay and sampling variation in shock is wide. Wanted link: BCSOR:117 BCSO:0548 Occupancy, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
