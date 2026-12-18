---
id: BCSO:0431
label: Host compatibility
module: M09
parent: Quality
constraints: A31, A36, A45, A57
predicates: none
links:
  - BCSOR:117 BCSO:0432 | quality of: the implanted artifact, graft or introduced agent bears this quality in relation to a named host
  - BCSOR:098 BCSO:0288 | has hazard: poor compatibility is the source of rejection, thrombosis, chronic inflammation and device-associated infection
  - BCSOR:027 BCSO:0749 | moderated by: self-nonself discrimination determines whether a graft or material is attacked
  - BCSOR:066 BCSO:0213 | has boundary condition: compatibility is specific to the implantation site, contact duration and host state, and does not transfer between them
  - BCSOR:041 BCSO:0144 | requires precondition: a declared compatibility assessment is a precondition of implantation or grafting
---
# BCSO:0431 Host compatibility

## 1. Identity
ID BCSO:0431, label Host compatibility, module M09 Intervention & Treatment Logic, release parent Quality (upper level), tier 3.
Release definition (RC-3.0 draft): "Degree to which an introduced artifact, graft or agent and the host coexist without rejection, degradation or harmful reaction."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality, but a relational one: it inheres in the pair of host and introduced entity, not in either alone. The same material is compatible in one site and not in another, which is why the release parent Quality is accepted here only with the host, site and duration declared as part of every instance. [authoring judgment]

## 3. Scope and distinctions
An instance names the introduced entity, the host, the site, the intended contact duration, the host immune and haemostatic state, and the evidence from which compatibility is asserted. Three families of instance: material biocompatibility, assessed by the test battery of the ISO 10993 series according to the nature and duration of body contact [S2, moderate]; immunological compatibility of grafts and transplants, assessed by blood group, HLA matching and donor-specific antibody screening [S4, moderate]; and the host response to a device as a foreign body, which proceeds through protein adsorption, acute and chronic inflammation, foreign-body giant cell formation and fibrous encapsulation [S3, high].
- Implanted artifact BCSO:0432: the bearer. Compatibility is a quality of that artifact in a host, not the artifact itself.
- Adverse effect BCSO:0149: a realized harm. Poor compatibility is a disposition to such harms; the two must not be conflated.
- Self-tolerance BCSO:0766 and Self-nonself discrimination BCSO:0749: the host mechanisms that decide the immunological part of compatibility.
- Contraindication BCSO:0145: a prior sensitization or an incompatible blood group functions as a contraindication; compatibility is the graded quality, contraindication the gate.
- Interaction BCSO:0146 and Agent-condition interaction BCSO:0411: effect-level interactions of agents. Compatibility is about coexistence of a persisting foreign entity with the host, which is a different question.
- Williams's point applies to the scope: "biocompatibility" names an appropriate host response for a specific application, not an absence of response, so a material is never compatible in the abstract [S3, high].

## 4. Necessary conditions
- An entity introduced into or onto the host and intended to persist for a declared period.
- A declared host, site and contact duration, since the quality is specific to all three (A45).
- An assessable host response: no instance exists without a response measurable as rejection, degradation, inflammation, thrombosis, infection or their absence.
- A declared intended function the coexistence must permit, because a fully inert object that blocks a vessel is not compatible.

## 5. Required attributes
- `introduced_entity_ref`, `host_ref`, `site`, `contact_duration_class` (transient, prolonged, permanent), `assessment_basis[]` (test battery, matching result, registry outcome), `immune_state`, `prior_sensitization`, `observed_response[]` with time index (A02), `function_preserved` flag.

## 6. Connections
- is_a Quality (release parent, upper level).
- quality of (BCSOR:117) BCSO:0432 Implanted artifact: the bearer, read in relation to a named host.
- has hazard (BCSOR:098) BCSO:0288 Hazard: incompatibility is a hazard source, which is why implantation is a governed action (A57).
- moderated by (BCSOR:027) BCSO:0749 Self-nonself discrimination: the host's discrimination machinery sets the immunological component.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: site, duration and host state limit any compatibility claim.
- requires precondition (BCSOR:041) BCSO:0144 Precondition: a compatibility assessment, matching or test battery result must exist before the artifact is placed (A17).
- Incoming: Function substitution BCSO:0403 depends on it, since a substituted function survives only while the substitute is tolerated; Defense-induced damage BCSO:0746 in M25 is the harm pathway when compatibility fails.

## 7. Domain profile bindings
A device profile can bind the ISO 10993 series for the material test battery and ISO 14971 for the risk process, and a transplantation profile can bind HLA nomenclature and blood group codes; the class itself spans materials, grafts and introduced organisms and has no single clean code, so binding is left to each profile [S2, moderate] [authoring judgment].

## 8. Physiological exemplar
A vascular graft or an intravascular catheter. Within seconds of placement, plasma proteins adsorb to the surface; platelets and the contact pathway are activated by the adsorbed layer; neutrophils and then macrophages accumulate; macrophages fuse into foreign-body giant cells and the implant is walled off in a fibrous capsule whose thickness depends on the material and the site [S3, high]. Each stage carries its own clinical consequence: thrombus formation on the surface, infection on a surface that host defences cannot reach, and encapsulation that isolates a sensor or an electrode from the tissue it must contact. In the haemorrhage case the relevant instance is the transfused red cell unit: ABO and RhD compatibility is checked before transfusion precisely because an incompatible unit causes acute haemolysis, and this is the clearest example in the running exemplar of a compatibility check gating a life-saving intervention [S5, high].

## 9. Failure and pathophysiology
Failure takes the host's side or the artifact's side. On the host's side: hyperacute and acute rejection of a graft driven by preformed or newly formed donor-specific antibody, acute haemolytic transfusion reaction after an ABO-incompatible unit, and chronic inflammation that does not resolve [S4, moderate] [S5, high]. On the artifact's side: material degradation, corrosion, particulate release and mechanical failure under host conditions [S2, moderate] [S3, high]. A third, shared failure is biofilm formation on the implant surface, where the material is tolerated but becomes a site that host defences and antibiotics cannot clear [S6, moderate]. The reasoning failure is treating a compatibility test result as a property of the material rather than of the material in this host at this site for this duration [S3, high].

## 10. Observables and measurement
Immunological: blood group and HLA typing, crossmatch, donor-specific antibody titre, graft function and biopsy grade. Material: the ISO 10993 endpoints appropriate to contact type and duration, among them cytotoxicity, sensitization, irritation, haemocompatibility and implantation response [S2, moderate]. Device-level: histology of the capsule, impedance or sensor drift for electrodes and sensors, and registry rates of revision, thrombosis and infection [S3, high] [S6, moderate].

## 11. Temporal behaviour
Staged over very different time scales: protein adsorption in seconds, acute inflammation over days, chronic inflammation and encapsulation over weeks, and degradation, corrosion or late rejection over months to years [S3, high]. Hyperacute rejection occurs within minutes of reperfusion where preformed antibody exists, and acute haemolytic transfusion reactions begin within minutes of an incompatible unit [S4, moderate] [S5, high]. A compatibility claim therefore needs a horizon, and a short-term test does not support a permanent implant.

## 12. Clinical reasoning use
Question: will this host tolerate this artifact at this site for as long as it is needed, and what will fail first if not? Ignoring the class produces two errors: placing a device on the basis of a bench test that never addressed the host state, and attributing a late device failure to mechanics when the host response caused it; the release row's why_needed, naming biocompatibility, graft rejection and device integration, holds [S1, high].

## 13. Intervention and pharmacological evidence
Pre-transfusion ABO and RhD compatibility testing is required practice and its omission causes acute haemolytic reactions [Evidence: guideline] [S5, high]. Immunosuppression after solid organ transplantation exists because immunological incompatibility is the default, and HLA matching and antibody screening select recipients for whom it can succeed [Evidence: guideline] [S4, moderate]. Biological evaluation of a device before use follows the ISO 10993 series, chosen by contact type and duration [Evidence: guideline] [S2, moderate]. The foreign-body reaction is a mechanistic account established in animal and explant studies [Evidence: mechanistic] [S3, high]. Device-related biofilm infection commonly requires removal of the device, because antimicrobial therapy alone frequently fails [Evidence: expert consensus] [S6, moderate].

## 14. Non-biological realization
Module or dependency compatibility, as the release row's translation note puts it: a plugin whose interface, resource use and failure behaviour let it coexist with the host process without destabilizing it. The structure carries across, including the site and duration conditionality, because a dependency that is safe in a batch job can be unsafe in a request path [S1, high]. Mapping kind: analogy; TM0, since nothing in the biological evidence transfers to the software case. [authoring judgment]

## 15. Mathematical representation
A vector-valued quality rather than a scalar: C = (c_immune, c_haemo, c_material, c_infective, c_mechanical) over a declared horizon H, each component with its own evidence and threshold, and the overall admissibility given by the conjunction rather than by a weighted sum, since a single failing component rules out use (A32, A57). Where a scalar is wanted, a survival formulation is more honest than a score: S(t) = P(no compatibility-attributable failure up to t), estimated from registry data, with the hazard decomposed by failure mode [authoring judgment]. For the matching case the relevant quantity is a discrete compatibility predicate over blood group and HLA with a crossmatch result, not a continuous degree [S4, moderate].

## 16. Parameters and ranges
- contact duration categories used to select the test battery | t_contact | limited up to 24 h, prolonged over 24 h to 30 days, long-term over 30 days | days | [S2, moderate]
- number of HLA loci conventionally considered in matching | n_HLA | 6 (A, B, DR) or 8 to 10 in extended matching | count | [S4, moderate]
- compatibility components assessed jointly before use | n_components | 5 (immune, haemocompatibility, material, infective, mechanical) | count | [authoring judgment]
- horizon over which a permanent implant's compatibility must hold | H_compat | intended service life of the device | years | [authoring judgment]

## 17. Computational realization
A `HostCompatibility` assessment record attached to a host-artifact pair: components, evidence references, horizon, and a decision. RT05 (semantic validator) refuses an assessment that names no host, site or duration; RT09 (assurance kernel) treats a missing or stale compatibility assessment as a hard precondition failure for an implantation or transfusion action, so P007 ActionAdmissible is FALSE rather than UNKNOWN; RT07 schedules the surveillance that the horizon implies; RT12 keeps the typing, crossmatch or test battery result replayable for later audit (A26). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, and its effect on reasoning runs through P007 ActionAdmissible as a precondition and hard contraindication rather than directly.

## 19. Executable check
`compatibility_admissible(host, artifact, site, horizon)` refuses when no assessment exists for the declared site and duration class, refuses when the assessment's horizon is shorter than the intended service life, refuses when a hard incompatibility such as ABO mismatch or a positive crossmatch is recorded, and refuses to generalize an assessment from one site or contact-duration class to another.

## 20. Falsifier
If devices of one material showed the same rate of host-attributable failure across sites and contact durations, and across hosts differing in immune state, the site-and-duration conditionality asserted here would be wrong and compatibility could be treated as a property of the material alone. If a graft with preformed donor-specific antibody at a high titre were regularly tolerated without immunosuppression, the immunological component in field 15 would be misspecified.

## 21. Competency questions
- Will this host tolerate this artifact at this site for the intended duration, and on what evidence?
- Which compatibility component is the weakest, and what would failing look like first?
- Does the assessment cover the contact duration actually planned, or a shorter one?

## 22. Axiom bindings
- A31 Boundary-condition obligation: site, duration and host state are the declared limits of any compatibility claim.
- A36 Reversibility awareness: an implanted artifact is costly or impossible to remove, so the evidence threshold for compatibility rises accordingly.
- A45 Reference contextuality: test batteries and matching results carry the population and method they were established in.
- A57 Hazard primacy: material hazards, containment and removal plans are identified before implantation rather than after failure.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0431.
- S2: International Organization for Standardization, ISO 10993-1, Biological evaluation of medical devices, Part 1: evaluation and testing within a risk management process; current edition and clause to confirm.
- S3: Anderson JM, Rodriguez A and Chang DT, 2008, Foreign body reaction to biomaterials, Seminars in Immunology 20(2):86 to 100, doi:10.1016/j.smim.2007.11.004.
- S4: Montgomery RA, Tatapudi VS, Leffell MS and Zachary AA, 2018, HLA in transplantation, Nature Reviews Nephrology 14(9):558 to 570; page for the matching discussion to confirm.
- S5: AABB, Standards for Blood Banks and Transfusion Services, pre-transfusion compatibility testing requirements; current edition and section to confirm.
- S6: Darouiche RO, 2004, Treatment of infections associated with surgical implants, New England Journal of Medicine 350(14):1422 to 1429.

## 24. Known gaps and limitations
Release finding: the release parent is the upper-level label Quality, but an instance inheres in a host-artifact pair rather than in a single bearer, so the class behaves like a relational quality; nothing in the release records that, and a reasoner that treats it as a property of the artifact alone will transfer it wrongly between hosts and sites. Release finding: the definition's "without rejection, degradation or harmful reaction" states the negative condition but not the positive one, that the intended function must survive the coexistence; field 4 adds it. Field 15 declines to give a scalar score, which means the class cannot currently be compared across artifacts, and a profile wanting ranking must define its own aggregation under A54. The ISO and AABB standards were cited from the author's knowledge of their scope; neither document was opened in this session, so clause and edition are unconfirmed. Wanted relation: "tolerated by / tolerates", for the host-artifact pair, which BCSOR:117 has quality of only approximates.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
