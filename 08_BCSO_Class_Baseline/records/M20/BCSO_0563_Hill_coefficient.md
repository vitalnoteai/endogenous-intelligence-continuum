---
id: BCSO:0563
label: Hill coefficient
module: M20
parent: Information content entity
constraints: A01, A34, A42, A56
predicates: none
links:
  - BCSOR:101 BCSO:0520 | derived from: the coefficient is a fitted slope parameter of a concentration-response relationship
  - BCSOR:102 BCSO:0558 | indicator of: a value above 1 is the usual indicator of cooperativity, though not a proof of it
  - BCSOR:027 BCSO:0651 | moderated by: downstream amplification can steepen a response curve without any cooperativity in binding
  - BCSOR:025 BCSO:0409 | contributes to: the steepness near the midpoint decides how large a dose step a titration rule may safely take
  - BCSOR:066 BCSO:0213 | the fitted value holds only within the concentration range and system from which it came
---
# BCSO:0563 Hill coefficient

## 1. Identity
ID BCSO:0563, label Hill coefficient, module M20 Pharmacodynamics & Modulation, release parent Information content entity.
Release definition (RC-3.0 draft, Tier 3): "A slope parameter describing the steepness of a concentration-response curve; values above 1 indicate switch-like behaviour from cooperativity or amplification."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
An information content entity: a fitted parameter, dimensionless, belonging to a curve and the dataset behind it rather than to a molecule. The parent fits. The definition's "indicate" is the right verb, since the coefficient is an indicator and not a mechanism. [authoring judgment]

## 3. Scope and distinctions
An instance is the fitted slope of one curve: the oxygen-haemoglobin dissociation curve's coefficient of roughly 2.7, a receptor binding curve's coefficient near 1, or a steep functional response curve in a highly amplified system [S1, high] [S2, high].
- Allosteric cooperativity BCSO:0558: heterotropic coupling between two different ligands, with factors alpha and beta. The Hill coefficient is homotropic and belongs to one ligand's own curve; the two senses of "cooperativity" are routinely conflated and the record keeps them apart.
- Half-maximal effective concentration BCSO:0539 and Half-maximal inhibitory concentration BCSO:0562: the position of the curve. The Hill coefficient is its steepness, and neither constrains the other.
- Signal amplification BCSO:0651 and Stimulus-response coupling efficiency BCSO:0571: a cascade can produce a functional coefficient above 1 from a binding coefficient of 1, which is why a functional nH is not evidence of cooperative binding.
- Non-monotonic dose-response BCSO:0547: a curve that reverses direction, which the Hill model cannot represent at all; fitting it returns a meaningless coefficient.
- Quantal dose-response relationship BCSO:0556: the slope of a population frequency curve is not a Hill coefficient, although both are called steepness; one is about molecules and one about individuals.
- An interpretative limit that belongs in scope: for binding, the fitted coefficient is a lower bound on the number of interacting sites, not an estimate of it [S3, high].

## 4. Necessary conditions
- A monotone, saturating curve with both plateaus constrained, since the slope is defined at the midpoint of that curve (A42).
- An adequate concentration range on both sides of the midpoint; a coefficient fitted from points clustered near the midpoint is not identified.
- A declared readout level: binding, receptor activation or downstream response, because the coefficient differs between them in the same system.
- A declared system and equilibrium status, since non-equilibrium conditions and ligand depletion both steepen curves artefactually (A56 for the regime-dependence of switch-like behaviour).

## 5. Required attributes
- `curve_ref`, `nH` with confidence interval, `readout_level`, `ligand_ref`, `target_or_response_ref`, `concentration_range`, `system_ref`, `fit_model`, `plateaus_attained`, `equilibrium_status`, `source_ref`.

## 6. Connections
- is_a Information content entity (upper level, not one of the 300).
- derived from (BCSOR:101) BCSO:0520 Concentration-response relationship: the coefficient exists only as a parameter of a fitted curve and inherits that curve's conditions.
- indicator of (BCSOR:102) BCSO:0558 Allosteric cooperativity: a value above 1 is the conventional indicator of cooperative behaviour, with the standing caveat that amplification produces the same signature.
- moderated by (BCSOR:027) BCSO:0651 Signal amplification: the value measured at a downstream readout is steepened by the cascade, so the same binding event gives different coefficients at different levels.
- contributes to (BCSOR:025) BCSO:0409 Titration rule: steepness sets how much response one dose step buys near the midpoint, and so it is an input to safe step size.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: the fitted value holds only within the concentration range and system it came from.
- Incoming: Concentration-response relationship BCSO:0520 and Occupancy BCSO:0548 name this class as a wanted link in their field 24.

## 7. Domain profile bindings
Not warranted: no clinical or standards terminology carries a code for a fitted curve-steepness parameter, and the assay itself is what laboratory standards code. [authoring judgment]

## 8. Physiological exemplar
Oxygen binding to haemoglobin: the sigmoid dissociation curve is conventionally fitted with a Hill coefficient of about 2.7, well below the four binding sites, which is the original and still the clearest demonstration that the coefficient is a lower bound on interacting sites rather than a count of them [S1, high] [S3, high]. In the haemorrhage exemplar the steepness is what matters clinically: because the curve is steep in its middle region, a fall in arterial oxygen tension in that region costs a disproportionate amount of saturation, while the flat upper region means a high tension buys little extra content; the same geometry is why oxygen delivery falls sharply once compensation for blood loss is exhausted [S1, high] [S4, moderate]. On the pharmacodynamic side of the same case, a steep exposure-response curve for a vasopressor makes small infusion changes produce large pressure changes near the midpoint, which is a controllability statement about titration rather than about receptors [S5, moderate] [authoring judgment].

## 9. Failure and pathophysiology
Artefactual steepening is the dominant failure: ligand depletion, non-equilibrium sampling, compound aggregation and cell-to-cell variability all raise the fitted coefficient, and each is far more common in practice than genuine cooperativity [S6, moderate] [S3, high]. Flattening is the mirror failure: a mixture of two receptor populations, or a heterogeneous tissue, yields a coefficient below 1 that is not negative cooperativity but a sum of curves [S2, high]. Model failure: a non-monotonic curve fitted with the Hill equation returns a value with no referent [S7, moderate]. The reasoning failure is to infer a mechanism from the number, in either direction, when the coefficient is only a description of shape.

## 10. Observables and measurement
Observable: the slope of log[(E - E_min)/(E_max - E)] against log[A], evaluated near the midpoint, dimensionless. Procedure: a concentration series spanning at least two orders of magnitude around the midpoint, four-parameter logistic fit with nH free and plateaus attained, with the confidence interval reported; a Hill plot is used to check whether the slope is constant across the range, since a single fitted nH assumes it is [S3, high] [S8, high]. Limits: the coefficient is a property of the fit and not of the system, it varies with readout level, and it cannot distinguish cooperativity from amplification or from artefact without an independent binding measurement [S3, high] [S6, moderate].

## 11. Temporal behaviour
A static parameter of a curve, with no time course of its own, but the fitted value drifts with the time at which the response is sampled: a kinetically unsettled system samples different points on different curves and yields a steeper fit, and curves read at a fixed early time in a slowly equilibrating system are systematically steeper than their equilibrium forms [S6, moderate]. Reported values should therefore state the sampling time with the curve.

## 12. Clinical reasoning use
Question: near the exposure this patient is at, how much does the response change for a given change in exposure? Steepness answers it, and it is the parameter that decides whether a variable can be titrated at all: a very steep curve means small exposure errors produce large response swings, and that is a safety property rather than an efficacy one. The error from ignoring the class is to plan titration steps from the midpoint alone, so that steps calibrated on a shallow curve are applied to a steep one [S5, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Exposure-response modelling for dose selection uses the fitted slope together with the midpoint, and a steep slope is treated as grounds for narrower dose increments and tighter monitoring; this is a modelling and regulatory practice argument rather than a trial result [Evidence: mechanistic] [S5, moderate]. The interpretation of the haemoglobin coefficient as a lower bound on interacting sites, and the warning against reading it as a site count, is a textbook mechanistic result [Evidence: mechanistic] [S3, high].

## 14. Non-biological realization
The switch-likeness of a gating nonlinearity: the exponent of a sigmoid that decides whether a controller's output moves gradually or snaps between regimes as its input crosses a threshold, and therefore whether the loop can be tuned in small steps at all. The transferable property is that steepness is a controllability parameter, independent of where the threshold sits. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Hill equation: E = E_max·[A]^nH / (EC50^nH + [A]^nH), equivalently E/E_max = 1/(1 + (EC50/[A])^nH). The log form log[(E/(E_max - E))] = nH·log[A] - nH·log EC50 is the Hill plot, whose slope is nH. The maximum fractional slope occurs at the midpoint and equals nH/4 per natural log unit of concentration, which is the formal sense in which nH measures steepness. Limiting readings: nH = 1 is the Langmuir case with independent sites; nH > 1 is positive cooperativity or amplification; nH < 1 is negative cooperativity or receptor heterogeneity; in binding, nH <= number of sites, with equality only for infinite cooperativity [S3, high] [S8, high].

## 16. Parameters and ranges
- fitted Hill coefficient of the declared curve | nH | 1 for independent sites; above 1 switch-like; below 1 heterogeneous or negatively cooperative | dimensionless | [S3, high]
- Hill coefficient of oxygen binding to human haemoglobin, the canonical cooperative value | nH_Hb | about 2.7 | dimensionless | [S1, high]
- half-maximal effective concentration, the position parameter the coefficient is fitted alongside | EC50 | per ligand, response and system; independent of nH | mol/L | [S8, high]
- maximal effect, which must be attained for the slope to be identified | E_max | plateau of the declared response measure | response units of the declared measure | [S8, high]
- maximal fractional slope of the response at the midpoint | dE/dlnA | nH/4 of E_max per natural log unit of concentration | dimensionless per ln concentration | [S3, high]
- number of interacting binding sites, which the coefficient bounds from below | n_sites | nH <= n_sites; equality only in the limit of infinite cooperativity | dimensionless | [S3, high]

## 17. Computational realization
A `HillCoefficient` record `{curve_ref, nH, ci, readout_level, ligand_ref, system_ref, concentration_range, plateaus_attained, equilibrium_status}` stored with the curve rather than with the agent. RT04 (type and unit checker) enforces dimensionless nH with a confidence interval (A34, A42); RT05 (semantic validator) refuses a coefficient fitted without attained plateaus, refuses to read a functional coefficient as a binding cooperativity, and refuses to fit the Hill model to a curve flagged non-monotonic; RT07 (plan composer) scales titration step size inversely with nH near the midpoint; RT11 (monitor) widens the response band it expects for a given exposure error when nH is high; RT09 (assurance kernel) treats a steep curve as a regime-change hazard rather than as a precision benefit (A56). [authoring judgment]

## 18. Predicate roles
No predicate in this release names this class in its source basis. The class is consumed by P007 ActionAdmissible, because a dose step admissible on a shallow curve may be inadmissible on a steep one, and by P016 SafeAbstentionRequired, since a curve steep enough that no safe step size exists at the current exposure is grounds for abstention rather than for a smaller step [S9, high].

## 19. Executable check
`hill_coefficient_valid(record)` requires a curve reference, the fitted value with an interval, the readout level, the concentration range and the equilibrium status. It refuses a value fitted from a range that does not span the midpoint on both sides; refuses to report a coefficient for a curve whose plateaus were not attained; refuses to treat a functional coefficient above 1 as evidence of cooperative binding without an independent binding measurement; and refuses to fit the model to a declared non-monotonic curve.

## 20. Falsifier
If a binding curve for a single-site target, measured at equilibrium without depletion, repeatedly fitted a coefficient materially above 1, the account that attributes steepness to cooperativity, amplification or artefact would be incomplete. At class level: if the fitted coefficient did not change between binding and downstream functional readouts in strongly amplified systems, the amplification explanation in the definition would be unsupported.

## 21. Competency questions
- How much does the response change for a small change in exposure at the current operating point?
- Is this curve steep because of cooperativity, because of amplification, or because of an assay artefact?
- What dose step is small enough to be safe on a curve of this steepness?

## 22. Axiom bindings
- A01 Contextualized identity: the value inherits the curve, readout level and system it was fitted in.
- A34 Semantic determinacy: the coefficient needs a declared dimensionless status and value domain, including values below 1.
- A42 Measurement determinacy: a fitted parameter is a measurement record and carries value, unit and uncertainty.
- A56 Regime awareness: a high coefficient is switch-like behaviour, so the model must not assume smooth reversible control near the midpoint.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier, with Boron WF and Boulpaep EL, 2016, Medical Physiology, 3rd edition, Elsevier, for the oxygen-haemoglobin curve (chapter and page to confirm for both); not opened in this session.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; pharmacodynamics chapter (edition and page to confirm); not opened in this session.
- S3: Goutelle S, Maurin M, Rougier F, Barbaut X, Bourguignon L, Ducher M and Maire P, 2008, The Hill equation: a review of its capabilities in pharmacological modelling, Fundamental and Clinical Pharmacology 22(6):633 to 648.
- S4: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318, doi:10.1152/ajpheart.1991.260.2.H305.
- S5: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams and Wilkins; exposure-response chapters (edition and page to confirm); not opened in this session, graded moderate.
- S6: Prinz H, 2010, Hill coefficients, dose-response curves and allosteric mechanisms, Journal of Chemical Biology 3(1):37 to 44; cited for artefactual steepening; graded moderate as a single source.
- S7: Lagarde WH, Benjamin R, Heerens AT et al. and the wider non-monotonic dose-response literature summarised in Vandenberg LN et al., 2012, Hormones and endocrine-disrupting chemicals: low-dose effects and nonmonotonic dose responses, Endocrine Reviews 33(3):378 to 455; cited only for the existence of non-monotonic curves that the Hill model cannot fit; graded moderate.
- S8: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S9: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P007 and P016.

## 24. Known gaps and limitations
Release finding: the definition says values above 1 "indicate switch-like behaviour from cooperativity or amplification", which omits the commonest real cause, namely assay artefact, and omits values below 1 entirely although receptor heterogeneity routinely produces them; the record reads the definition as describing the typical interpretation and not the full value domain. Second finding: the class is named after the biochemical coefficient but is used in this release for functional curves too, where the fitted slope is not a binding cooperativity at all; nothing in the release obliges the readout level to be declared, so A42 and the required attributes do that work. Third: "cooperativity" in this definition is homotropic while Allosteric cooperativity BCSO:0558 is heterotropic, and the BCSOR:102 indicator-of link between them is the only place the release marks that they are different concepts; a reader following the link without reading field 3 may conflate them. Fourth: no relation in this release expresses "is the slope of" or "is a shape parameter of"; BCSOR:101 derived from carries it only loosely, and the same relation is used for quite different derivations elsewhere in the module.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0: coherent specification only, not independently reviewed or tested.
