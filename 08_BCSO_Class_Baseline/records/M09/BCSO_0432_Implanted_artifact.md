---
id: BCSO:0432
label: Implanted artifact
module: M09
parent: BCSO:0003
constraints: A01, A21, A36, A57
predicates: none
links:
  - BCSOR:001 BCSO:0001 | part of: once placed, it is a component part of the host system under the declared boundary
  - BCSOR:004 BCSO:0013 | has function: it persistently realizes, replaces or augments a declared function of the host
  - BCSOR:117 BCSO:0431 | has quality: host compatibility, read for this host, site and intended duration
  - BCSOR:098 BCSO:0288 | has hazard: device infection, lead or component failure, migration, and the harm of removal
  - BCSOR:025 BCSO:0403 | contributes to: an implant is the standing means by which function substitution is delivered
  - BCSOR:041 BCSO:0406 | requires precondition: a monitoring plan for the device's own lifecycle must exist before placement
---
# BCSO:0432 Implanted artifact

## 1. Identity
ID BCSO:0432, label Implanted artifact, module M09 Intervention & Treatment Logic, release parent BCSO:0003 Component, tier 3.
Release definition (RC-3.0 draft): "An engineered artifact placed within the focal system boundary that persistently realizes, replaces or augments a function."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A material entity that becomes a component of the host system once placed: the parent Component BCSO:0003 fits, and the class is distinctive precisely because an engineered object crosses the system boundary BCSO:0004 and is thereafter inside it (A01). The implantation is an intervention; the implant is not. [authoring judgment]

## 3. Scope and distinctions
Instances: cardiac implantable electronic devices (pacemakers, defibrillators), prosthetic joints and heart valves, vascular stents and grafts, intraocular lenses, cochlear implants, insulin pumps and continuous glucose sensors, and implanted drug depots. The common features are persistence inside the boundary, an engineered origin, and a function delivered to the host.
- Component BCSO:0003: the parent. The subclass is marked by engineered origin and by having been placed deliberately.
- Function substitution BCSO:0403: the process of taking over a function. The implant is the means; placing it is the intervention; substituting the function is what it accomplishes.
- Structural intervention BCSO:0425: the act of changing structure. Implantation is one such act, and the implant is its persisting result.
- Host compatibility BCSO:0431: a quality the implant bears in a given host, not the implant itself.
- Supportive intervention BCSO:0136 and Bridging intervention BCSO:0413: an implant may serve either, and a device placed as a bridge has a declared end point, which changes its monitoring plan.
- A transplanted organ or a transfused unit is not an implanted artifact, because it is not engineered; it shares the compatibility question and nothing else.
- A transient catheter or an endotracheal tube is not an implant in this sense: persistence is part of the definition, and a profile must set the duration threshold it uses.

## 4. Necessary conditions
- An engineered artifact, not a biological graft.
- Placement inside the declared focal system boundary, so that it is a part of the system thereafter (A01).
- Persistence: it remains in place over a period in which the host's own processes act on it.
- A declared function it realizes, replaces or augments; an inert object with no function is a foreign body, not an implanted artifact.

## 5. Required attributes
- `device_identifier` (unique device identification where available), `model` and `version`, `site`, `implantation_event_ref`, `intended_function`, `service_life`, `power_source` and `expected_depletion` where applicable, `monitoring_plan_ref`, `compatibility_assessment_ref`, `removal_plan`, `conditional_safety_constraints` such as MRI conditions.

## 6. Connections
- is_a BCSO:0003 Component (release parent, M01).
- part of (BCSOR:001) BCSO:0001 System: after placement it is a part of the host system, which is what makes its failures system failures.
- has function (BCSOR:004) BCSO:0013 Function: the function it realizes, replaces or augments is declared and monitored.
- has quality (BCSOR:117) BCSO:0431 Host compatibility: the quality that decides whether the coexistence holds for the needed duration.
- has hazard (BCSOR:098) BCSO:0288 Hazard: infection, component or lead failure, migration, erosion, and the hazard of extraction itself.
- contributes to (BCSOR:025) BCSO:0403 Function substitution: the implant is the standing means of substitution, as against an intermittent external support.
- requires precondition (BCSOR:041) BCSO:0406 Monitoring plan: a device-lifecycle monitoring plan, including battery and lead surveillance, must exist before placement.
- Incoming: Structural intervention BCSO:0425 is the act that places it; Reversibility BCSO:0424 is low for most implants, which raises the evidence threshold (A36); Implementation failure BCSO:0437 in M10 covers the case where the device was placed but is not doing its job.

## 7. Domain profile bindings
A device profile can bind device identifiers through a unique device identification system and device types through SNOMED CT physical object codes; this record asserts the existence of such bindings in general terms rather than naming individual codes, because the author could not verify specific code values in this session [authoring judgment].

## 8. Physiological exemplar
A cardiac implantable electronic device. A pacemaker or defibrillator generator is placed in a subcutaneous or submuscular pocket with transvenous leads to the right heart; the device substitutes the function of impulse generation or of rhythm termination, draws on a finite battery, and is in permanent contact with both the pocket tissue and the endovascular space [S2, moderate]. Its lifecycle has stages the host's physiology does not: battery depletion leading to elective replacement, lead insulation failure, pocket haematoma, and device-related infection, which usually requires complete system extraction because antimicrobial therapy with retained hardware frequently fails [S2, moderate] [S3, moderate]. In the haemorrhage case the class enters indirectly and importantly: a patient in shock with a defibrillator or a prosthetic valve carries a device whose behaviour changes with the physiology around it, and anticoagulation for a mechanical valve is itself a bleeding risk that interacts with the resuscitation [S4, moderate] [authoring judgment].

## 9. Failure and pathophysiology
Implants fail in ways the host's own parts do not. Infection on the surface, where biofilm shields organisms from host defences and antibiotics, so that cure usually requires removal [S3, moderate] [S5, moderate]. Mechanical and electrical failure: lead fracture or insulation breach, valve thrombosis or structural deterioration, stent fracture, bearing wear and particulate release. Energy exhaustion, a failure mode with a predictable date. Host-side failure: encapsulation that isolates a sensor or electrode, migration, and erosion. And interaction with the environment: magnetic resonance imaging is permitted only within a device's declared conditions, so an implant constrains later care [S2, moderate]. The reasoning failure is treating a device as a static fix rather than a part with its own lifecycle, which the release row's why_needed states correctly [S1, high].

## 10. Observables and measurement
Device-specific interrogation data: battery voltage and estimated longevity, lead impedance, pacing threshold and sensing amplitude for cardiac devices; imaging for position, integrity and surrounding collection; function-level measures of whether the substituted function is being delivered; and infection markers with blood cultures where device infection is suspected [S2, moderate] [S3, moderate].

## 11. Temporal behaviour
Three overlapping clocks: the host response (seconds to weeks, as in field 11 of Host compatibility BCSO:0431), the service life of the device (years, ending in a predictable replacement for battery-powered devices), and the surveillance interval, which must be shorter than the time in which a failure would become harmful. Early device infection presents within weeks of the procedure and late infection months to years after it, so a single post-procedural clear period does not close the question [S2, moderate] [S3, moderate].

## 12. Clinical reasoning use
Question: what in this patient is being done by a device rather than by the patient, how long will the device keep doing it, and what happens when it stops? Ignoring the class produces characteristic errors: reading preserved function as recovery when a device is supplying it (A07), missing device infection as a source of unexplained bacteraemia, and planning imaging or surgery without the device's constraints; the release row's why_needed holds [S1, high].

## 13. Intervention and pharmacological evidence
Complete device removal is recommended for established cardiac implantable electronic device infection, because retention with antimicrobial therapy alone has high failure rates [Evidence: guideline] [S2, moderate] [S3, moderate]. Infection of surgical implants generally requires device removal or exchange when biofilm is established [Evidence: expert consensus] [S5, moderate]. Mechanical heart valves require lifelong anticoagulation, which is itself a hazard in haemorrhage [Evidence: guideline] [S4, moderate]. Device-specific conditions govern later magnetic resonance imaging, so the implant alters subsequent diagnostic options [Evidence: guideline] [S2, moderate].

## 14. Non-biological realization
An embedded plugin, tool or prosthetic module inside an agent architecture, as the release row's translation note has it: it sits inside the trust and process boundary, supplies a capability the base system lacks, has its own version and failure modes, and cannot be removed without the capability going with it [S1, high]. The lifecycle reading transfers well, the compatibility reading only as analogy. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Two coupled representations. A reliability model for the artifact: survival S_d(t) = exp(−∫_0^t h_d(u) du) with the hazard decomposed into infection, mechanical failure and energy exhaustion, the last of which is near-deterministic and better modelled as a remaining-charge state Q(t) = Q_0 − ∫ i(u) du with a replacement threshold. And a function model for the host: the delivered function F(t) = F_host(t) + F_device(t)·1[device functioning], which makes explicit that measured function is a sum and that device failure reveals the host's own level rather than causing a new deficit (A07) [authoring judgment].

## 16. Parameters and ranges
- cardiac implantable electronic device infection rate reported in contemporary series | r_CIED_inf | about 1 to 2 | percent of implants | [S2, moderate]
- typical generator service life before elective replacement for an implanted pulse generator | L_gen | about 5 to 12 | years | [S2, moderate]
- device-attributable share of measured function | F_device_share | F_device/(F_host + F_device) | dimensionless | [authoring judgment]
- surveillance interval that must be shorter than the time to harm from an undetected failure | T_surveil | device-specific, from the monitoring plan | months | [authoring judgment]

## 17. Computational realization
An `ImplantedArtifact` record in the host's state: identifier, model, version, site, function supplied, service life, surveillance schedule, compatibility assessment and constraints. RT01 (state store) keeps it as a persistent part of the system rather than as an event in the history; RT05 (semantic validator) refuses a recovery assertion that counts device-supplied function as the host's own (A07); RT07 raises surveillance obligations from the monitoring plan and flags an approaching replacement threshold; RT09 (assurance kernel) treats declared device constraints, such as imaging conditions, as hard constraints on later actions; RT12 pins model and version so a later failure can be traced. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names this class, though it materially affects P002 Compensated and P009 Recovered, since device-supplied function is external support rather than the host's own, and those predicates read it through the function and support terms.

## 19. Executable check
`implant_state(record)` refuses a record with no device identifier, site or intended function, refuses a recovery or compensation assertion that attributes device-supplied function to the host, refuses a planned action that violates a declared device constraint such as an imaging condition, and refuses a monitoring plan whose surveillance interval exceeds the declared time-to-harm for an undetected device failure.

## 20. Falsifier
If device-related infections were reliably cured by antimicrobial therapy with the hardware retained, the removal rationale cited in field 13 would be wrong. If, on explant, a long-dwelling implant showed none of the staged host response described in field 8 of Host compatibility BCSO:0431, the foreign-body account this record relies on would not apply to that class of artifact.

## 21. Competency questions
- Which of this patient's functions are being supplied by an implanted artifact, and for how much longer?
- What is the device's current state: battery, integrity, position, infection?
- Does the implant constrain the next planned investigation or intervention?

## 22. Axiom bindings
- A01 Contextualized identity: the artifact is inside a declared boundary, which is what makes it a part rather than an environment.
- A21 Adverse response monitoring: device benefit and device harm are monitored together over the whole service life.
- A36 Reversibility awareness: removal is costly or hazardous, so the evidence and authority thresholds for placement are higher.
- A57 Hazard primacy: hazards, surveillance and a removal plan are identified before placement, not after failure.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0432.
- S2: Blomström-Lundqvist C, Traykov V, Erba PA et al., 2020, European Heart Rhythm Association international consensus document on how to prevent, diagnose, and treat cardiac implantable electronic device infections, Europace 22(4):515 to 549; section and page to confirm.
- S3: Baddour LM, Epstein AE, Erickson CC et al., 2010, Update on cardiovascular implantable electronic device infections and their management: a scientific statement from the American Heart Association, Circulation 121(3):458 to 477.
- S4: Otto CM, Nishimura RA, Bonow RO et al., 2021, 2020 ACC/AHA guideline for the management of patients with valvular heart disease, Circulation 143(5):e72 to e227; section on prosthetic valve anticoagulation, page to confirm.
- S5: Darouiche RO, 2004, Treatment of infections associated with surgical implants, New England Journal of Medicine 350(14):1422 to 1429.

## 24. Known gaps and limitations
Release finding: the definition requires persistence but sets no duration threshold, so it does not separate an implant from a prolonged indwelling catheter; a profile must declare the threshold it uses, and field 4 says so. Release finding: the parent Component BCSO:0003 is right for what the artifact becomes but says nothing about its engineered origin or its own lifecycle, which are the two features that make the class worth having; the lifecycle is carried here in field 15 rather than in the release row. The infection rate and generator longevity in field 16 are cited from consensus documents at the level of ranges, and the author did not open the documents in this session. Wanted relation: "has service life" or "has lifecycle stage", since a device's own ageing is not a Phase BCSO:0229 of a host process and BCSOR:109 has phase reads awkwardly for it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
