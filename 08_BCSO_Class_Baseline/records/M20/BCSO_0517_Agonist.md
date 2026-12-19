---
id: BCSO:0517
label: Agonist
module: M20
parent: BCSO:0523
constraints: A01, A16, A21, A45
predicates: none
links:
  - BCSOR:120 BCSO:0635 | binds: an agonist occupies a recognition site on a receptor
  - BCSOR:122 BCSO:0529 | acts at: the receptor is the target interaction through which its effect begins
  - BCSOR:024 BCSO:0636 | an agonist causes signal transduction in the receiving unit
  - BCSOR:046 BCSO:0147 | an agonist given as an intervention has a declared expected response
  - BCSOR:043 BCSO:0518 | an agonist interacts with an antagonist at a shared site, the interaction being surmountable or not
---
# BCSO:0517 Agonist

## 1. Identity
ID BCSO:0517, label Agonist, module M20 Pharmacodynamics & Modulation, RC-3.0 parent BCSO:0523 Ligand.
RC-3.0 definition: "A ligand that binds a receptor and alters its state to produce a response (IUPHAR)."
Development record against the canonical RC-3.0 release; RC-2.2 is archived in archive/RC-2.2/.

## 2. Ontological category
A role: Ligand plus positive efficacy at a named receptor and pathway. The role is contextual twice over, because the same molecule may be an agonist at one receptor and an antagonist at another, and a partial agonist can behave as an antagonist in a low-reserve system [S1, high].

## 3. Scope and distinctions
An instance is a named entity activating a named receptor: noradrenaline at alpha-1 and beta-1 adrenoceptors, adrenaline at beta-2, vasopressin at V1a receptors.
- Antagonist BCSO:0518: binds without producing a response, and reduces the response to an agonist.
- Partial agonist BCSO:0528: a subclass of this class whose ceiling is below the system maximum; it reduces full-agonist responses when co-present, so it carries both behaviours.
- Inverse agonist (BCSO:0541, Tier 2): reduces constitutive activity below baseline; not an agonist on this definition.
- Activator (BCSO:0532, Tier 2): increases activity of a non-receptor target such as an enzyme or channel; Agonist is reserved for receptors by the release definition.
- Modulator BCSO:0526: changes the gain or threshold of an ongoing function; an agonist supplies the drive itself rather than tuning it. Where an agonist is given to replace an absent endogenous signal, the Modulation reading is wrong and the Agonist reading is right.

## 4. Necessary conditions
- Binding at a receptor site (inherited from Ligand BCSO:0523).
- Positive efficacy at that receptor: a state change follows occupancy. Remove it and the entity is an antagonist or a silent binder.
- A response measurable in the declared system. Remove the system and the role claim cannot be graded (A45).

## 5. Required attributes
- `entity_ref`, `receptor_ref`, `pathway`, `efficacy_ref` (tau or alpha with reference agonist), `affinity_ref`, `origin` (endogenous or administered), `response_measure`, `system_ref`, and for therapeutic use a declared expected response and monitoring criterion (A16, A21).

## 6. Connections
- is_a BCSO:0523 Ligand (release parent).
- binds (BCSOR:120) BCSO:0635 Receptor: the defining association.
- acts at (BCSOR:122) BCSO:0529 Pharmacological target: the receptor is the site of action through which the whole effect chain starts.
- causes (BCSOR:024) BCSO:0636 Signal transduction: occupancy with positive efficacy produces a receiver state change.
- expected to produce (BCSOR:046) BCSO:0147 Expected response: an administered agonist carries a predicted, monitored response, as any intervention does.
- interacts with (BCSOR:043) BCSO:0518 Antagonist: at a shared site the two compete, and the competition is surmountable for a reversible competitive pair.
- Incoming: Partial agonist BCSO:0528 is a subclass; Endogenous ligand BCSO:0522 overlaps it for transmitters and hormones; Mechanism of action BCSO:0524 names it.

## 7. Domain profile bindings
Not warranted: drug terminologies code substances and products, and mechanism-of-action vocabularies code agent classes such as "adrenergic agonist" rather than the ligand-receptor role instance this class names. [authoring judgment]

## 8. Physiological exemplar
Noradrenaline infused for septic or haemorrhagic shock. At vascular alpha-1 adrenoceptors it acts as an agonist, raising systemic vascular resistance; at cardiac beta-1 adrenoceptors it adds modest inotropy and chronotropy, with little beta-2 action compared with adrenaline [S1, high] [S2, moderate]. Typical infusion rates are 0.01 to 1 microgram/kg/min in common practice (the US label doses 8 to 12 then 2 to 4 microgram/min [S3, moderate]), titrated to effect, in septic shock to an initial mean arterial pressure target of 65 mmHg [S4, high]. Its action is short-lived, with a plasma half-life of about 2 to 3 minutes, so the agonist role switches off within minutes of stopping the infusion [S3, moderate].

## 9. Failure and pathophysiology
Agonist action fails by desensitization (receptor phosphorylation, uncoupling, internalisation and downregulation during sustained exposure), which is the mechanism behind rising vasopressor requirements over hours [S1, high]; by downstream failure (acidosis, hypoxia, depleted energy substrate), where binding and efficacy are intact but the effector cannot respond [S2, moderate]; and by competition, where an antagonist occupies the same sites, as in a beta-blocked patient whose chronotropic response is blunted [S1, high] [S5, moderate]. A separate pathological form is excess: unopposed alpha-1 agonism raises afterload and can reduce cardiac output and splanchnic perfusion while the pressure number improves, which is the "treat the number" error of A05 made in pharmacological form [S2, moderate].

## 10. Observables and measurement
The role is read from a response, not from the ligand: for a vasopressor, mean arterial pressure (mmHg), systemic vascular resistance (dyn·s·cm^-5), heart rate (beats/min), and perfusion markers such as lactate (mmol/L) and urine output (mL/kg/h) [S4, high] [S2, moderate]. In the laboratory the role is established by a concentration-response curve with a positive upper asymptote and its blockade by a selective antagonist [S6, high].

## 11. Temporal behaviour
Onset and offset follow exposure, not binding kinetics, for fast-dissociating agonists: for infused noradrenaline the haemodynamic effect appears within a minute or two of a rate change and decays with a similar time course [S3, moderate]. Over hours, efficacy drifts downward with desensitization; over days, receptor downregulation can require dose escalation that is not explained by the illness [S1, high].

## 12. Clinical reasoning use
Question: is the drive at this receptor present, adequate and still being converted into response? This separates "needs more agonist" from "needs a different mechanism", and both from "the pressure is adequate but perfusion is not". The error from ignoring the class is to treat all pressure support as interchangeable, ignoring which receptor is being driven and what else that receptor does [S2, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Noradrenaline is recommended as the first-line vasopressor in septic shock, with an initial mean arterial pressure target of 65 mmHg rather than a higher target [Evidence: guideline] [S4, high]. The 65 mmHg target rests on randomised comparison of higher and lower targets showing no mortality benefit from a higher target, with more atrial fibrillation in the high-target group [Evidence: RCT] [S7, moderate]. In haemorrhagic shock, vasopressor agonism supports pressure but does not replace haemorrhage control and blood products; it is a bridge, and the volume deficit persists under it [Evidence: guideline] [S8, moderate].

## 14. Non-biological realization
An input that activates a module in the direction of its native signal: a control token or steering vector applied at the module's own input channel, producing the behaviour the channel exists to produce rather than reshaping how the channel responds. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With occupancy f_occ = [A]/([A] + KA) and positive efficacy, the response in the operational model is E = Emax·tau·[A]/(KA + [A](1 + tau)), giving the sigmoid E = Emax,obs·[A]^nH/(EC50^nH + [A]^nH) on a log-concentration axis, with Emax,obs = Emax·tau/(1 + tau) and EC50 = KA/(1 + tau). A full agonist has tau >> 1 and so EC50 << KA, the formal statement of receptor reserve [S6, high] [S9, high].

## 16. Parameters and ranges
- operational efficacy of a full agonist | tau | >> 1, commonly tens to hundreds in high-reserve tissue | dimensionless | [S9, high]
- intrinsic activity of a full agonist | alpha | 1 by definition of the reference | dimensionless | [S1, high]
- half-maximal effective concentration | EC50 | K_A/(1 + tau) | mol/L | [S9, high]
- Hill slope of a simple agonist curve | nH | about 1 for simple mass-action binding; above 1 with cooperativity or amplification | dimensionless | [S6, high]
- noradrenaline infusion rate range in shock (weight-based bedside range from common practice, not stated on the US label, which doses 8 to 12 then 2 to 4 microgram/min) | D_NA | 0.01 to 1 | microgram/kg/min | [authoring judgment]
- mean arterial pressure target for titration in septic shock | MAP_target | 65 | mmHg | [S4, high]
- noradrenaline plasma half-life | t_half_NA | about 2 to 3 | min | [S3, moderate]

## 17. Computational realization
An `AgonistRole` edge extending the ligand edge with `{efficacy_ref, pathway, sign: positive}`, and a dose-response block that reads exposure, KA, tau and nH to predict response. RT05 (semantic validator) refuses an agonist edge with no efficacy value and refuses to infer activation from a ligand edge alone; RT08 (planner) may propose an agonist as an intervention only with a target, rationale, expected response and monitoring criterion attached (A16); RT11 (monitor) tracks response and harm channels together (A21) and treats a falling response at constant exposure as a desensitization candidate rather than as an under-dosing signal; RT09 (assurance kernel) gates escalation above the declared range. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. An agonist intervention is an action argument to P007 ActionAdmissible and the target-and-rationale half of P018 MechanismMatched; the release predicate text requires that the intervention's target and rationale link to a maintained mechanism, and "alpha-1 agonism raises vascular tone" is exactly such a link [S10, high]. P017 ReassessmentRequired fires when the response to adequate agonist exposure is absent or outside its expected window.

## 19. Executable check
`agonist_response(exposure, K_A, tau, n_H, E_max)` returns a predicted response with uncertainty. It refuses to run without an efficacy parameter; refuses to classify an entity as an agonist when its fitted asymptote is indistinguishable from baseline; refuses to treat a rise in mean arterial pressure alone as evidence of adequate response when perfusion markers are absent or worsening; and refuses to attribute a lost response to under-dosing when exposure is unchanged and the response fell over hours.

## 20. Falsifier
If a selective antagonist at the named receptor, at a concentration known to occupy it, failed to reduce the entity's response in the same system, the response does not run through that receptor and the role assertion is wrong. Clinically: if a patient with pharmacologically complete blockade of the named receptor showed the full expected response to the agent, the named receptor is not where the effect begins.

## 21. Competency questions
- Which receptor is being driven, with what efficacy, and what else does that receptor do in this patient?
- Is a rising dose requirement explained by illness severity, by desensitization, or by competition at the site?
- Does the pressure response to this agonist correspond to a perfusion response, or only to a number?

## 22. Axiom bindings
- A01 Contextualized identity: the agonist role holds relative to a declared receptor, pathway and system.
- A16 Intervention rationale: an administered agonist references target, rationale, expected response and monitoring criterion.
- A21 Adverse response monitoring: alpha-1 agonism needs perfusion and ischaemia monitoring alongside pressure.
- A45 Reference contextuality: full and partial agonism are graded against a named reference agonist in a named preparation.

## 23. Source register
- S1: Ritter JM, Flower RJ, Henderson G, Loke YK, MacEwan D, Robinson E and Fullerton J, 2023, Rang and Dale's Pharmacology, 10th edition, Elsevier; chapters on how drugs act, adrenergic transmission and desensitization (chapter and page to confirm); not verified online in this pass.
- S2: Brunton LL and Knollmann BC (eds), 2023, Goodman and Gilman's The Pharmacological Basis of Therapeutics, 14th edition, McGraw Hill; adrenergic agonists and antagonists chapter (edition and page to confirm); not verified online in this pass.
- S3: Norepinephrine bitartrate injection, US prescribing information, DailyMed, National Library of Medicine; dosage and administration and clinical pharmacology sections (label version and revision date to confirm); not verified online in this pass.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S5: Baker JG, 2005, The selectivity of beta-adrenoceptor antagonists at the human beta1, beta2 and beta3 adrenoceptors, British Journal of Pharmacology 144(3):317 to 322; individual constants not independently re-verified for this record.
- S6: Neubig RR, Spedding M, Kenakin T and Christopoulos A, 2003, International Union of Pharmacology Committee on Receptor Nomenclature and Drug Classification. XXXVIII. Update on terms and symbols in quantitative pharmacology, Pharmacological Reviews 55(4):597 to 606.
- S7: Asfar P et al., 2014, High versus low blood-pressure target in patients with septic shock, New England Journal of Medicine 370(17):1583 to 1593.
- S8: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S9: Black JW and Leff P, 1983, Operational models of pharmacological agonism, Proceedings of the Royal Society of London Series B 220(1219):141 to 162.
- S10: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P007, P017 and P018.

## 24. Known gaps and limitations
Release finding: the release definition restricts Agonist to receptors, while the sibling class Activator BCSO:0532 covers non-receptor targets; that boundary is defensible but means a drug activating an enzyme is not an agonist in this ontology, which conflicts with loose clinical usage and should be stated in the profile documentation. The definition also does not distinguish full from partial agonism, so Partial agonist BCSO:0528 sits under it and inherits "produces a response" without inheriting "produces the maximal response"; that is consistent but makes the parent's phrase "a response" load-bearing. Wanted links: BCSOR:117 BCSO:0564 Intrinsic activity, Tier 3; BCSOR:027 BCSO:0557 Receptor reserve, Tier 2.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
