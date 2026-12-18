---
id: BCSO:0608
label: Prodrug
module: M21
parent: BCSO:0574
constraints: A16, A12, A39, A21
predicates: none
links:
  - BCSOR:124 BCSO:0610 | transformed into: a prodrug is transformed into the product that carries its activity
  - BCSOR:124 BCSO:0586 | transformed into: the product a prodrug is converted to is an active metabolite
  - BCSOR:041 BCSO:0589 | requires precondition: giving a prodrug requires that the activating biotransformation pathway be intact
  - BCSOR:027 BCSO:0604 | moderated by: activation is moderated by the patient's pathway capacity phenotype
  - BCSOR:025 BCSO:0150 | contributes to: failed activation contributes to nonresponse that is easily mistaken for a wrong mechanism
  - BCSOR:098 BCSO:0288 | has hazard: unusually fast or extensive activation carries the hazard of active-form toxicity at an ordinary dose
---
# BCSO:0608 Prodrug

## 1. Identity
ID BCSO:0608, label Prodrug, module M21 Pharmacokinetics & Exposure, release parent BCSO:0574 Administered agent (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "Administered agent with little or no intrinsic activity that requires biotransformation to yield its active form."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role borne by an administered entity: the role of being given in order to be converted. The parent Administered agent (BCSO:0574) is itself a role class, so the is_a reading holds; what distinguishes a prodrug is where its activity sits, which is a relational fact about the agent and the host's pathways rather than a property of the molecule alone. [authoring judgment]

## 3. Scope and distinctions
An instance is one agent given in a regimen where its effect depends on conversion: codeine requiring CYP2D6 for conversion to morphine; clopidogrel requiring CYP2C19 for its active thiol metabolite; enalapril hydrolysed by esterases to enalaprilat.
- Active metabolite BCSO:0586: the product that carries the activity. The pair is defined together; what makes the parent a prodrug is that it has little or no activity of its own.
- Administered agent BCSO:0574 (parent): the general role. Test: remove the host's converting pathway. An ordinary active agent still works; a prodrug does not.
- Transformation product BCSO:0610: the general product class; a prodrug's active form is one.
- Biotransformation BCSO:0589: the process that does the converting, not the agent.
- Delivery formulation BCSO:0593: a formulation also changes what reaches the system, but by release and absorption rather than by chemical conversion.
- Borderline: an agent with modest intrinsic activity whose metabolite does most of the work is a matter of degree, and the instance must declare the relative activity rather than assert the role.

## 4. Necessary conditions
- Little or no intrinsic activity at the declared target, stated as relative potency against the active form.
- Dependence on a declared host pathway (enzymatic or chemical) for conversion.
- The active form must reach the target: a prodrug converted at a site from which the product cannot distribute is inactive in practice, so the site of activation is part of the instance.

## 5. Required attributes
- `agent_ref`, `active_form_ref`, `activating_pathway_ref`, `activation_site`, `relative_intrinsic_activity`, `fraction_converted`, `activation_rate` or `lag`, `phenotype_dependency`, `interaction_sensitivity`, `regime`.

## 6. Connections
- is_a BCSO:0574 Administered agent (parent).
- transformed into (BCSOR:124) BCSO:0610 Transformation product: the general product it yields.
- transformed into (BCSOR:124) BCSO:0586 Active metabolite: specifically, an active product, which for a prodrug is the whole point.
- requires precondition (BCSOR:041) BCSO:0589 Biotransformation: an intact activating pathway.
- moderated by (BCSOR:027) BCSO:0604 Pathway capacity phenotype.
- contributes to (BCSOR:025) BCSO:0150 Nonresponse: when activation fails.
- has hazard (BCSOR:098) BCSO:0288 Hazard: excessive active form in ultrarapid conversion.
- Incoming: BCSO:0606 Pathway inhibition contributes to nonresponse through this class; BCSO:0604 causes nonresponse of agents in this role.
- Wanted: BCSO:0622 Phenoconversion (Tier 3), since an inhibited normal metabolizer fails a prodrug exactly as a genetic poor metabolizer does.

## 7. Domain profile bindings
Not warranted: being a prodrug is a relational property of an agent and its host pathway rather than a coded substance attribute, and drug terminologies code the substance, not its activation dependence.

## 8. Physiological exemplar
Three patterns. Chemical or esterase hydrolysis, independent of polymorphic enzymes: enalapril is hydrolysed to enalaprilat, with the active form's peak concentration appearing hours after the dose rather than with it, so the lag is kinetic, not pharmacodynamic [S3, moderate]. Polymorphic activation, where the host's category decides the outcome: codeine is O-demethylated by CYP2D6 to morphine, which carries essentially all of the analgesia, so poor metabolizers get little effect while ultrarapid metabolizers form morphine unusually fast; guidance therefore advises avoiding codeine in both groups [S1, moderate]. Activation that is also a known interaction target: clopidogrel requires CYP2C19 for its active metabolite, and its label carries a warning about diminished effectiveness in poor metabolizers [S2, moderate]. In the shared shock exemplar no prodrug is used for haemodynamic support, which is the point: an unstable patient is given agents that act as administered (noradrenaline, esmolol), because conversion capacity in hepatic and splanchnic hypoperfusion is uncertain [S4, high] [authoring judgment].

## 9. Failure and pathophysiology
Activation failure produces nonresponse that looks like a wrong diagnosis, tolerance, or non-adherence, because the drug chart shows an adequate dose of a drug known to work [S1, moderate]. Over-activation produces active-form toxicity at an ordinary dose [S1, moderate]. Both are concentrated in the patients whose pathway capacity is furthest from the population mean, by genotype or by inhibition [S1, moderate] [S2, moderate]. Two less obvious failures: a prodrug activated in the liver will under-perform when hepatic perfusion falls, and a prodrug whose active form is cleared by an impaired route accumulates even when conversion is normal [S5, high].

## 10. Observables and measurement
Measured as the active-form concentration or the metabolite-to-parent ratio in plasma, and clinically as the pharmacodynamic effect the active form is supposed to produce (platelet reactivity for clopidogrel, analgesia for codeine) [S2, moderate] [S5, high]. Genotype or phenotype of the activating pathway predicts rather than measures conversion (A03) [S1, moderate].

## 11. Temporal behaviour
Effect onset is delayed by conversion, so the time course of effect follows the active form, not the parent: for a hydrolysed prodrug the active form's peak is hours after an oral dose [S3, moderate]. The duration is set by the active form's own half-life, which may be much longer than the parent's, so stopping the prodrug does not stop the effect at the parent's washout [S5, high]. Where activation is slow relative to elimination of the parent, the fraction converted, not the rate, limits the effect. [authoring judgment]

## 12. Clinical reasoning use
Question: does this agent work as given, or does it need the patient to convert it, and can this patient convert it now? The error from ignoring the role is escalating the dose of an unconvertible prodrug (in the poor metabolizer) or missing the source of toxicity (in the ultrarapid one), and in both cases attributing the result to the diagnosis rather than to the disposition. [authoring judgment] Where response must be fast and certain, the prodrug role is a reason to choose a different agent [S1, moderate].

## 13. Intervention and pharmacological evidence
CPIC guidance recommends avoiding codeine in CYP2D6 poor and ultrarapid metabolizers and choosing an alternative opioid that does not need that pathway [Evidence: guideline] [S1, moderate]. The clopidogrel label warns of diminished antiplatelet effect in CYP2C19 poor metabolizers and points to alternatives [Evidence: guideline] [S2, moderate]. The activation step itself, and the delay it causes, is established mechanistically and from label pharmacokinetics [Evidence: mechanistic] [S3, moderate] [S5, high].

## 14. Non-biological realization
A latent instruction that only acts after the system processes it: a template, macro or serialized payload that is inert until expansion, so whether it has any effect depends on the receiving system's parser rather than on the sender. The safety reading is the same as the clinical one in reverse: a payload that looks inert can become active in a system that expands it, which is why injection-style failures are a property of the host's processing, not of the input as delivered. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Sequential first-order conversion: dA_P/dt = -(CL_act + CL_other)·C_P/V_P for the prodrug, dA_M/dt = f_act·(CL_act·C_P/V_P) - CL_M·C_M/V_M for the active form, where f_act is the fraction of the metabolised parent appearing as active form. At steady state the active form's exposure is AUC_M = F·Dose·f_m,act·f_act/CL_M, with f_m,act = CL_act/CL_P the share of parent clearance running through the activating pathway. Loss of that pathway scales AUC_M by the factor by which f_m,act falls, which is why a poor metabolizer's active-form exposure can approach zero while the parent's exposure rises.

## 16. Parameters and ranges
- fraction of parent clearance through the activating pathway | f_m_act | agent-specific, 0 to 1 | dimensionless | [S5, high]
- fraction of metabolised parent appearing as active form | f_act | agent-specific, 0 to 1 | dimensionless | [S5, high]
- time to peak active form after oral enalapril | t_max_enalaprilat | about 3 to 4 | h | [S3, moderate]
- CYP2D6 poor metabolizer frequency, European-ancestry populations | f_PM_CYP2D6 | about 5 to 10 | percent | [S1, moderate]
- relative intrinsic activity of prodrug to active form | rel_act_prodrug | near 0 by definition of the role | dimensionless | [authoring judgment]

## 17. Computational realization
An `Agent{role: prodrug, active_form_ref, activating_pathway_ref, f_m_act, f_act}` whose effect model is attached to the active form, not to the parent. RT05 (semantic validator) refuses an effect prediction computed from the prodrug's own concentration, and refuses a prodrug regimen when the activating pathway is declared absent or strongly inhibited without an explicit override (A12, A16); RT07 (reasoning engine) simulates the sequential model and reports the active-form exposure; RT06 (monitoring scheduler) monitors the pharmacodynamic endpoint over the active form's time course rather than the parent's (A21). [authoring judgment]

## 18. Predicate roles
No release predicate names this class. The prodrug role is what lets P017 ReassessmentRequired reach the right conclusion on a non-responding patient: before P018 MechanismMatched is allowed to reject the mechanism, the record must show that the active form was actually formed. [authoring judgment]

## 19. Executable check
`prodrug_exposure(agent, patient)` returns active-form exposure. It refuses to compute effect from the parent's concentration, refuses a prodrug with no declared active form or activating pathway, refuses a declared prodrug whose relative intrinsic activity is stated as substantial (the role does not apply), refuses an activation pathway the patient's phenotype declares non-functional unless an alternative pathway is declared, and refuses a washout computed from the parent's half-life when the active form's is longer.

## 20. Falsifier
If a patient with a confirmed non-functional activating pathway obtained the full expected effect from a declared prodrug, with the active form undetectable in plasma, the claim that activity requires conversion would be wrong for that agent, and the role assignment would need withdrawing.

## 21. Competency questions
- Does this agent need host conversion before it can act, and by which pathway?
- Can this patient run that pathway now, given genotype, co-medication and organ perfusion?
- Whose time course governs the effect and the washout, the parent's or the active form's?

## 22. Axiom bindings
- A16 Intervention rationale: prescribing a prodrug must reference the activating pathway as part of the mechanism and expected response.
- A12 Uncertainty explicitness: unknown activating-pathway capacity is recorded as unknown, not as normal.
- A39 Model-error allowance: activation parameters from healthy volunteers are out of distribution in hepatic hypoperfusion and under strong inhibition.
- A21 Adverse response monitoring: monitoring must cover both failure to activate and excessive active-form exposure, concurrently.

## 23. Source register
- S1: Clinical Pharmacogenetics Implementation Consortium (CPIC) guideline for CYP2D6, OPRM1 and COMT genotypes and codeine, tramadol and other opioid therapy, Clinical Pharmacology and Therapeutics (2021 update; volume and pages to confirm).
- S2: Sanofi and Bristol-Myers Squibb, PLAVIX (clopidogrel bisulfate) tablets, US prescribing information, warnings on diminished antiplatelet effect in CYP2C19 poor metabolizers and clinical pharmacology (revision to confirm).
- S3: Merck, VASOTEC (enalapril maleate) tablets, US prescribing information, clinical pharmacology (revision to confirm).
- S4: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S5: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).

## 24. Known gaps and limitations
Release finding: the parent Administered agent (BCSO:0574) is a role class, so Prodrug is a role within a role, and nothing in the release says whether roles may be subtyped; if they may not, the class belongs under Role directly with a relation to the administered agent. Release finding: BCSOR:041 requires precondition has an intervention or decision as its domain, while the bearer here is an agent, so the link to Biotransformation BCSO:0589 is a stretch; the clean form would be a relation such as "requires pathway" from an agent to a disposition process, or the precondition should hang off the Dosing regimen BCSO:0402 instead. Release finding: BCSOR:124 transformed into points at both Transformation product BCSO:0610 and Active metabolite BCSO:0586, which are parent and child, so the pair of links states the same conversion at two levels of specificity; a single link to the child would lose the general reading and a single link to the parent would lose the activity, which suggests the relation needs a product-role qualifier. The relative-activity row in field 16 is definitional rather than measured, and the codeine fraction converted to morphine is not given a number here because the cited guideline reports phenotype-dependent ranges rather than one value. Wanted link: BCSOR:027 BCSO:0622 Phenoconversion, Tier 3.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
