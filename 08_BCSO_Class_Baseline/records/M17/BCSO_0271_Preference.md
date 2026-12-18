---
id: BCSO:0271
label: Preference
module: M17
parent: Information content entity
constraints: A13, A38, A52
predicates: none
links:
  - BCSOR:064 BCSO:0267 | maps to: a preference ordering maps to a utility when the representation axioms hold
  - BCSOR:095 BCSO:0277 | aggregated by: preferences of several stakeholders are combined only by a declared rule
  - BCSOR:031 BCSO:0109 | has provenance: who stated the preference, how it was elicited, and when
  - BCSOR:060 BCSO:0196 | recorded in: a preference is recorded in clinical documentation such as an advance directive
  - BCSOR:032 BCSO:0104 | has uncertainty: preferences may be unstated, inferred by a proxy, or unstable
---
# BCSO:0271 Preference

## 1. Identity
ID BCSO:0271, label Preference, module M17 Decision, Objective & Value Semantics, RC-3.0 parent Information content entity.
RC-3.0 definition: "A stakeholder- or policy-linked ordering or choice among outcomes, interventions, or trade-offs."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a recorded ordering or choice attributed to a stakeholder or policy. The mental state of preferring is not modelled; what the system holds is the declared or elicited ordering. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names its holder (patient, proxy, clinician, institution or policy), the options ordered, the ordering or choice, and how it was obtained. A Jehovah's Witness patient's documented refusal of allogeneic blood components is one.
- Utility BCSO:0267: a numerical or ordered representation of preference. A preference can exist without a utility (an ordering with no numbers, or one that violates the representation axioms).
- Objective BCSO:0266: what a decision process is declared to pursue. A preference informs which objectives are adopted and in which order, but it is held by a stakeholder, not by the process.
- Risk tolerance BCSO:0272: an attitude toward uncertainty and consequence; a specific kind of preference about gambles that the RC-2.2 core, carried into RC-3.0 gives its own class.
- Policy BCSO:0179: a governance artifact. A policy may hold a preference (BCSOR:091 runs from agent, role or policy), but the policy is the holder, not the preference.

## 4. Necessary conditions
- A holder: a stakeholder or a policy. An ordering attributed to no one is not a preference in this sense.
- A set of options (outcomes, interventions or trade-offs).
- An ordering or a choice among them.

## 5. Required attributes
- `holder_ref` (agent, role or policy), `option_set_ref`, `ordering` or `choice`, `strength` where elicited, `elicitation_method` or source (stated, documented, proxy, inferred), `capacity_status` of the holder at the time where relevant, `scope` (which decisions it applies to), `time`, `review_by`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- maps to (BCSOR:064) BCSO:0267 Utility: a time trade-off turns a ranking of disability states into utilities.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: patient and family disagree; a declared rule (patient's own stated wish first, then a legally recognized proxy) combines them, not an average.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: stated by the patient on admission, witnessed, or inferred by a proxy.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation: advance directive, advance decision to refuse treatment, or goals-of-care note.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: an unconscious haemorrhaging patient with no documentation has unknown preferences, which is not the same as no preference.
- Incoming: holders link here with has preference (BCSOR:091); Decision policy BCSO:0274 does.

## 7. Domain profile bindings
Not warranted: preference content varies by decision, and no clinical terminology code captures a stakeholder-linked ordering cleanly as a class.

## 8. Physiological exemplar
A patient with major haemorrhage who has validly refused blood components shifts management to the options left: early surgical or radiological haemorrhage control, tranexamic acid, cell salvage where acceptable to the patient, and tolerance of lower haemoglobin [S1, moderate]. The physiology does not change (oxygen delivery still falls with haemoglobin), but the set of admissible interventions does. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning fails when preferences are assumed rather than asked, when a clinician's or population's ordering is substituted for the patient's, when a preference stated in one context is applied in another, and when several stakeholders' preferences are averaged as if a neutral aggregate existed [S2, high] [S3, high]. Arrow showed that no rule for aggregating individual orderings into a social ordering satisfies a small set of reasonable conditions at once, so every aggregation rule embodies a choice (A52) [S3, high].

## 10. Observables and measurement
Preferences are elicited or documented, not measured physically: stated choice, ranking, discrete choice experiments, standard gamble or time trade-off, or a written directive [S4, high]. Reliability depends on method, framing and the holder's capacity at the time. [S2, moderate]

## 11. Temporal behaviour
Preferences can change with information, experience and circumstance; a documented preference carries a date and should be reconfirmed when the situation differs from the one it anticipated [S2, moderate]. In an emergency, the time available to elicit preferences may be minutes or none. [authoring judgment]

## 12. Clinical reasoning use
Question: what does the person on whose behalf we decide want, among the options available? The error from ignoring the class is technically correct care that the patient did not want, or a refused intervention given because the refusal was not recorded where the team looked. [authoring judgment]

## 13. Intervention and pharmacological evidence
Patient decision aids increase knowledge, the accuracy of risk perception and the match between choices and patients' stated values [Evidence: RCT] [S4, high]. No pharmacological intervention acts on preference. [authoring judgment]

## 14. Non-biological realization
Pairwise human preference labels used to train a reward model in reinforcement learning from human feedback, or a customer's ranked delivery options in a logistics system. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A binary relation ≽_h on an option set X for holder h (x ≽_h y: h weakly prefers x to y), complete and transitive when rational in the classical sense, or a choice function C_h(S) ⊆ S for subsets S of X [S5, high]. Representation by a utility U_h with x ≽_h y ⇔ U_h(x) ≥ U_h(y) exists for every complete, transitive ordering on a finite set [S5, high]; extension to countable sets is a standard result not taken from S5 [authoring judgment]. Group aggregation is a declared function F(≽_1, …, ≽_n), subject to Arrow's impossibility result [S3, high].

## 16. Parameters and ranges
Not warranted: a preference is an ordering specific to a holder and decision, so no population numbers apply to it.

## 17. Computational realization
A `Preference` record linked to a holder and an option set, with provenance and scope. RT09 treats a valid refusal of a specific intervention as a hard block on that intervention for that patient, not as a weight; RT05 uses graded preferences in option ranking; RT12 records which preferences were consulted. The runtime refuses to aggregate preferences of different holders without a declared rule and authority (A52), and reports unknown preferences as UNKNOWN (A12). [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names preference in its source basis or takes it directly as an argument.

## 19. Executable check
`validate_preference(p)` confirms a holder, option set, ordering or choice, provenance and date. It refuses a preference with no holder, refuses to apply a preference outside its declared scope without review, and refuses to merge preferences from several holders without a declared aggregation rule.

## 20. Falsifier
If recording holder, provenance and scope of preferences did not change how often care contrary to a patient's documented wishes was given, compared with free-text notes alone, the structured class would add nothing for that use.

## 21. Competency questions
- Whose preference is this, how was it obtained, and when?
- Does it apply to the decision at hand, or to a different situation?
- Where preferences conflict, which declared rule and authority decide?

## 22. Axiom bindings
- A13 Provenance requirement: a preference used in a high-consequence decision needs a reconstructable origin.
- A38 Goal plurality: conflicting preferences require declared priorities or authority.
- A52 Value plurality: aggregating preferences is not value-neutral without an explicit rule and authority.

## 23. Source register
- S1: Klein AA et al., 2019, Association of Anaesthetists: anaesthesia and peri-operative care for Jehovah's Witnesses and patients who refuse blood, Anaesthesia 74(1):74 to 82, doi:10.1111/anae.14441, PMID 30270470; verified 2026-12-18.
- S2: Barry MJ and Edgman-Levitan S, 2012, Shared decision making: the pinnacle of patient-centered care, New England Journal of Medicine 366(9):780 to 781.
- S3: Arrow KJ, Social Choice and Individual Values, 1951, Wiley, New York (2nd edition 1963; page not verified; 1951 date confirmed through Baumol's review, Econometrica 1952, doi:10.2307/1907815; 3rd edition Yale University Press, doi:10.12987/9780300186987; publisher of the 1951 and 1963 editions not separately web-checked); verified 2026-12-18.
- S4: Stacey D et al., 2017, Decision aids for people facing health treatment or screening decisions, Cochrane Database of Systematic Reviews 4:CD001431.
- S5: Mas-Colell A, Whinston MD and Green JR, Microeconomic Theory, 1995, Oxford University Press, New York, chapter 1 (page not verified; existence and date confirmed through a 1996 review, Estudios económicos, doi:10.52292/j.estudecon.1996.463; chapter content not web-checked); verified 2026-12-18.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): BCSOR:091 has preference runs from holder to preference, but there is no inverse "held by", so a preference record cannot name its holder by a link and carries it as an attribute. A refusal of treatment acts as a hard constraint, yet Preference is not a Requirement or Contraindication in the frozen hierarchy; profiles must say when a preference becomes a block. Capacity and legal validity of a refusal are jurisdiction-specific and not modelled here.
Source check 2026-12-18: field 15 cited S5 chapter 1 for utility representation on countable sets; that chapter, as recalled and not yet web-checked, states the result for finite sets, so the S5 claim was narrowed to finite sets and the countable extension marked authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
